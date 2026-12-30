import re
from urllib.parse import urlencode

from playwright.async_api import Page

from app.schemas.flat import FlatCreate
from app.schemas.search import DealType, SearchCriteria
from app.scrapers.base import BaseScraper


class CianScraper(BaseScraper):
    """Scraper for cian.ru"""

    name = "cian"
    base_url = "https://www.cian.ru"

    def build_search_url(self, criteria: SearchCriteria) -> str:
        """Build Cian search URL from criteria."""
        # Cian uses path-based URLs like /cat.php?deal_type=rent&...
        params = {}

        # Deal type
        if criteria.deal_type == DealType.RENT:
            params["deal_type"] = "rent"
            params["type"] = "4"  # Flat for rent
        else:
            params["deal_type"] = "sale"
            params["type"] = "4"

        # Rooms
        if criteria.rooms_min is not None or criteria.rooms_max is not None:
            rooms = []
            min_r = criteria.rooms_min or 1
            max_r = criteria.rooms_max or 5
            for r in range(min_r, max_r + 1):
                rooms.append(str(r if r <= 5 else 6))  # 6 = studio or 5+
            params["room"] = rooms

        # Price
        if criteria.price_min:
            params["minprice"] = criteria.price_min
        if criteria.price_max:
            params["maxprice"] = criteria.price_max

        # Area
        if criteria.area_min:
            params["mintarea"] = criteria.area_min
        if criteria.area_max:
            params["maxtarea"] = criteria.area_max

        # Floor constraints
        if criteria.not_first_floor:
            params["is_first_floor"] = "0"
        if criteria.not_last_floor:
            params["is_last_floor"] = "0"

        # Metro distance
        if criteria.metro_distance_max:
            params["foot_min"] = criteria.metro_distance_max

        # City (default Moscow = 1)
        params["region"] = "1"

        return f"{self.base_url}/cat.php?{urlencode(params, doseq=True)}"

    async def search(self, criteria: SearchCriteria) -> list[FlatCreate]:
        """Search Cian for flats."""
        if not self.context:
            raise RuntimeError("Scraper not set up. Call setup() first.")

        flats: list[FlatCreate] = []
        page = await self.context.new_page()

        try:
            url = self.build_search_url(criteria)
            await page.goto(url, wait_until="networkidle")

            # Wait for listings to load
            await page.wait_for_selector("[data-name='CardComponent']", timeout=10000)

            # Parse all listing cards
            cards = await page.query_selector_all("[data-name='CardComponent']")

            for card in cards:
                try:
                    flat = await self._parse_card(page, card)
                    if flat:
                        flats.append(flat)
                except Exception:
                    continue  # Skip failed cards

        finally:
            await page.close()

        return flats

    async def _parse_card(self, page: Page, card) -> FlatCreate | None:
        """Parse a single listing card."""
        # Get link and ID
        link_el = await card.query_selector("a[href*='/flat/']")
        if not link_el:
            return None

        url = await link_el.get_attribute("href") or ""
        external_id = self._extract_id_from_url(url)

        # Price
        price_el = await card.query_selector("[data-mark='MainPrice']")
        price_text = await price_el.inner_text() if price_el else "0"
        price = self._parse_price(price_text)

        # Title with rooms and area
        title_el = await card.query_selector("[data-name='LinkArea']")
        title = await title_el.inner_text() if title_el else ""
        rooms, area = self._parse_title(title)

        # Address
        address_el = await card.query_selector("[data-name='GeoLabel']")
        address = await address_el.inner_text() if address_el else ""

        # Metro
        metro_el = await card.query_selector("[data-name='Underground']")
        metro_station = None
        metro_distance = None
        if metro_el:
            metro_text = await metro_el.inner_text()
            metro_station, metro_distance = self._parse_metro(metro_text)

        # Floor
        floor_el = await card.query_selector("[data-name='FloorLabel']")
        floor, total_floors = None, None
        if floor_el:
            floor_text = await floor_el.inner_text()
            floor, total_floors = self._parse_floor(floor_text)

        return FlatCreate(
            source=self.name,
            external_id=external_id,
            url=url,
            price=price,
            rooms=rooms,
            area=area,
            floor=floor,
            total_floors=total_floors,
            address=address,
            metro_station=metro_station,
            metro_distance_min=metro_distance,
        )

    def _extract_id_from_url(self, url: str) -> str:
        """Extract flat ID from Cian URL."""
        match = re.search(r"/flat/(\d+)/", url)
        return match.group(1) if match else url

    def _parse_price(self, text: str) -> int:
        """Parse price from text like '45 000 ₽/мес.'"""
        digits = re.sub(r"[^\d]", "", text)
        return int(digits) if digits else 0

    def _parse_title(self, title: str) -> tuple[int | None, float | None]:
        """Parse rooms and area from title like '2-комн. кв., 54 м²'"""
        rooms = None
        area = None

        rooms_match = re.search(r"(\d+)-комн", title)
        if rooms_match:
            rooms = int(rooms_match.group(1))
        elif "студия" in title.lower():
            rooms = 0

        area_match = re.search(r"(\d+(?:[.,]\d+)?)\s*м²", title)
        if area_match:
            area = float(area_match.group(1).replace(",", "."))

        return rooms, area

    def _parse_metro(self, text: str) -> tuple[str | None, int | None]:
        """Parse metro station and walking time."""
        # Format: "Парк Культуры • 5 мин."
        parts = text.split("•")
        station = parts[0].strip() if parts else None

        distance = None
        if len(parts) > 1:
            dist_match = re.search(r"(\d+)", parts[1])
            if dist_match:
                distance = int(dist_match.group(1))

        return station, distance

    def _parse_floor(self, text: str) -> tuple[int | None, int | None]:
        """Parse floor from text like '5/9 этаж'"""
        match = re.search(r"(\d+)/(\d+)", text)
        if match:
            return int(match.group(1)), int(match.group(2))
        return None, None
