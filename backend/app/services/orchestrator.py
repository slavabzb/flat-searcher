import asyncio
import json

from playwright.async_api import async_playwright
from sqlalchemy.orm import Session

from app.models import Flat, Search, SearchResult, SiteConfig
from app.schemas.flat import FlatCreate
from app.schemas.search import RankingWeights, SearchCriteria
from app.scrapers import SCRAPERS
from app.services.ranker import Ranker


class SearchOrchestrator:
    """Orchestrates search across multiple realty sites."""

    def __init__(self, db: Session):
        self.db = db
        self.ranker = Ranker()

    async def run_search(self, search: Search) -> list[Flat]:
        """
        Run search across all configured sites.

        Args:
            search: Search object with criteria and ranking weights

        Returns:
            List of found flats, ranked by score
        """
        criteria = SearchCriteria.model_validate_json(search.criteria)
        weights = None
        if search.ranking_weights:
            weights = RankingWeights.model_validate_json(search.ranking_weights)

        # Get site configurations with cookies
        site_configs = self._get_site_configs(criteria.sites)

        all_flats: list[FlatCreate] = []

        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)

            try:
                # Run scrapers in parallel
                tasks = []
                for site_name in criteria.sites:
                    if site_name not in SCRAPERS:
                        continue

                    cookies = site_configs.get(site_name, [])
                    scraper_class = SCRAPERS[site_name]
                    scraper = scraper_class(cookies=cookies)

                    tasks.append(self._run_scraper(browser, scraper, criteria))

                results = await asyncio.gather(*tasks, return_exceptions=True)

                for result in results:
                    if isinstance(result, Exception):
                        # Log error but continue with other sites
                        print(f"Scraper error: {result}")
                        continue
                    all_flats.extend(result)

            finally:
                await browser.close()

        # Save flats to database
        db_flats = self._save_flats(all_flats)

        # Rank flats
        if weights:
            ranked_flats = self.ranker.rank(db_flats, criteria, weights)
        else:
            ranked_flats = [(flat, 0.0) for flat in db_flats]

        # Save search results
        self._save_search_results(search, ranked_flats)

        return [flat for flat, _ in ranked_flats]

    async def _run_scraper(self, browser, scraper, criteria: SearchCriteria) -> list[FlatCreate]:
        """Run a single scraper."""
        await scraper.setup(browser)
        try:
            return await scraper.search(criteria)
        finally:
            await scraper.teardown()

    def _get_site_configs(self, sites: list[str]) -> dict[str, list[dict]]:
        """Get cookie configurations for requested sites."""
        configs = {}
        for config in self.db.query(SiteConfig).filter(SiteConfig.site.in_(sites)).all():
            if config.cookies:
                configs[config.site] = json.loads(config.cookies)
        return configs

    def _save_flats(self, flats: list[FlatCreate]) -> list[Flat]:
        """Save or update flats in database."""
        db_flats = []

        for flat_data in flats:
            # Check if flat already exists
            existing = (
                self.db.query(Flat)
                .filter(Flat.source == flat_data.source, Flat.external_id == flat_data.external_id)
                .first()
            )

            if existing:
                # Update existing flat
                for key, value in flat_data.model_dump().items():
                    if key != "photos":
                        setattr(existing, key, value)
                existing.photos = json.dumps(flat_data.photos)
                db_flats.append(existing)
            else:
                # Create new flat
                flat = Flat(
                    **flat_data.model_dump(exclude={"photos"}),
                    photos=json.dumps(flat_data.photos),
                )
                self.db.add(flat)
                db_flats.append(flat)

        self.db.commit()
        return db_flats

    def _save_search_results(self, search: Search, ranked_flats: list[tuple[Flat, float]]) -> None:
        """Save search results with scores."""
        for flat, score in ranked_flats:
            result = SearchResult(
                search_id=search.id,
                flat_id=flat.id,
                score=score,
            )
            self.db.add(result)

        search.status = "completed"
        self.db.commit()
