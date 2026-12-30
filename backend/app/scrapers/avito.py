import re
from urllib.parse import urlencode

from playwright.async_api import Page

from app.schemas.flat import FlatCreate
from app.schemas.search import DealType, SearchCriteria
from app.scrapers.base import BaseScraper


class AvitoScraper(BaseScraper):
    """Scraper for avito.ru"""

    name = "avito"
    base_url = "https://www.avito.ru"

    def build_search_url(self, criteria: SearchCriteria) -> str:
        """Build Avito search URL from criteria."""
        # Avito URL structure: /moskva/kvartiry/sdam-ASgBAgICAUSSA8gQ
        city_slug = "moskva"  # TODO: map city names to slugs

        if criteria.deal_type == DealType.RENT:
            category = "kvartiry/sdam"
            base_path = f"{self.base_url}/{city_slug}/{category}"
        else:
            category = "kvartiry/prodam"
            base_path = f"{self.base_url}/{city_slug}/{category}"

        params = {}

        # Price
        if criteria.price_min:
            params["pmin"] = criteria.price_min
        if criteria.price_max:
            params["pmax"] = criteria.price_max

        # Rooms - Avito uses specific parameter format
        if criteria.rooms_min or criteria.rooms_max:
            # This is simplified - Avito has complex room filtering
            pass

        return f"{base_path}?{urlencode(params)}" if params else base_path

    async def search(self, criteria: SearchCriteria) -> list[FlatCreate]:
        """Search Avito for flats."""
        if not self.context:
            raise RuntimeError("Scraper not set up. Call setup() first.")

        flats: list[FlatCreate] = []
        page = await self.context.new_page()

        try:
            url = self.build_search_url(criteria)
            await page.goto(url, wait_until="networkidle")

            # Wait for listings
            await page.wait_for_selector("[data-marker='item']", timeout=10000)

            # Parse listings
            items = await page.query_selector_all("[data-marker='item']")

            for item in items:
                try:
                    flat = await self._parse_item(page, item)
                    if flat:
                        flats.append(flat)
                except Exception:
                    continue

        finally:
            await page.close()

        return flats

    async def _parse_item(self, page: Page, item) -> FlatCreate | None:
        """Parse a single Avito listing item."""
        # Get link
        link_el = await item.query_selector("[data-marker='item-title']")
        if not link_el:
            return None

        url = await link_el.get_attribute("href") or ""
        if not url.startswith("http"):
            url = f"{self.base_url}{url}"

        external_id = self._extract_id_from_url(url)

        # Title
        title = await link_el.inner_text()
        rooms, area = self._parse_title(title)

        # Price
        price_el = await item.query_selector("[data-marker='item-price']")
        price_text = await price_el.inner_text() if price_el else "0"
        price = self._parse_price(price_text)

        # Address / Location
        location_el = await item.query_selector("[data-marker='item-address']")
        address = await location_el.inner_text() if location_el else ""

        # Metro (if shown)
        metro_el = await item.query_selector("[class*='metro']")
        metro_station = None
        metro_distance = None
        if metro_el:
            metro_text = await metro_el.inner_text()
            metro_station, metro_distance = self._parse_metro(metro_text)

        return FlatCreate(
            source=self.name,
            external_id=external_id,
            url=url,
            price=price,
            rooms=rooms,
            area=area,
            address=address,
            metro_station=metro_station,
            metro_distance_min=metro_distance,
        )

    def _extract_id_from_url(self, url: str) -> str:
        """Extract item ID from Avito URL."""
        match = re.search(r"_(\d+)$", url)
        return match.group(1) if match else url

    def _parse_price(self, text: str) -> int:
        """Parse price from text."""
        digits = re.sub(r"[^\d]", "", text)
        return int(digits) if digits else 0

    def _parse_title(self, title: str) -> tuple[int | None, float | None]:
        """Parse rooms and area from Avito title."""
        rooms = None
        area = None

        # Avito format: "1-к. квартира, 35 м², 5/9 эт."
        rooms_match = re.search(r"(\d+)-к", title)
        if rooms_match:
            rooms = int(rooms_match.group(1))
        elif "студия" in title.lower():
            rooms = 0

        area_match = re.search(r"(\d+(?:[.,]\d+)?)\s*м²", title)
        if area_match:
            area = float(area_match.group(1).replace(",", "."))

        return rooms, area

    def _parse_metro(self, text: str) -> tuple[str | None, int | None]:
        """Parse metro info from Avito."""
        # Various formats possible
        station = text.strip()
        distance = None

        dist_match = re.search(r"(\d+)\s*мин", text)
        if dist_match:
            distance = int(dist_match.group(1))
            station = re.sub(r"\d+\s*мин.*", "", text).strip()

        return station if station else None, distance
