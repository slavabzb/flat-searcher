import re
from urllib.parse import urlencode

from playwright.async_api import Page

from app.schemas.flat import FlatCreate
from app.schemas.search import DealType, SearchCriteria
from app.scrapers.base import BaseScraper


class YandexRealtyScraper(BaseScraper):
    """Scraper for realty.yandex.ru"""

    name = "yandex"
    base_url = "https://realty.yandex.ru"

    def build_search_url(self, criteria: SearchCriteria) -> str:
        """Build Yandex Realty search URL."""
        # Yandex URL: /moskva/snyat/kvartira/?...
        city_slug = "moskva"

        if criteria.deal_type == DealType.RENT:
            action = "snyat"
        else:
            action = "kupit"

        base_path = f"{self.base_url}/{city_slug}/{action}/kvartira/"

        params = {}

        # Price
        if criteria.price_min:
            params["priceMin"] = criteria.price_min
        if criteria.price_max:
            params["priceMax"] = criteria.price_max

        # Rooms
        if criteria.rooms_min or criteria.rooms_max:
            rooms_list = []
            min_r = criteria.rooms_min or 1
            max_r = criteria.rooms_max or 5
            for r in range(min_r, min(max_r + 1, 6)):
                rooms_list.append(str(r))
            if rooms_list:
                params["roomsTotal"] = rooms_list

        # Area
        if criteria.area_min:
            params["areaMin"] = criteria.area_min
        if criteria.area_max:
            params["areaMax"] = criteria.area_max

        # Floor
        if criteria.not_first_floor:
            params["floorExceptFirst"] = "YES"
        if criteria.not_last_floor:
            params["lastFloor"] = "NO"

        # Metro distance
        if criteria.metro_distance_max:
            params["timeToMetro"] = criteria.metro_distance_max

        return f"{base_path}?{urlencode(params, doseq=True)}" if params else base_path

    async def search(self, criteria: SearchCriteria) -> list[FlatCreate]:
        """Search Yandex Realty for flats."""
        if not self.context:
            raise RuntimeError("Scraper not set up. Call setup() first.")

        flats: list[FlatCreate] = []
        page = await self.context.new_page()

        try:
            url = self.build_search_url(criteria)
            await page.goto(url, wait_until="networkidle")

            # Wait for listings
            await page.wait_for_selector("[data-test='offer-snippet']", timeout=10000)

            # Parse listings
            items = await page.query_selector_all("[data-test='offer-snippet']")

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
        """Parse a single Yandex Realty listing."""
        # Get link
        link_el = await item.query_selector("a[href*='/offer/']")
        if not link_el:
            return None

        url = await link_el.get_attribute("href") or ""
        if not url.startswith("http"):
            url = f"{self.base_url}{url}"

        external_id = self._extract_id_from_url(url)

        # Title with rooms/area
        title_el = await item.query_selector("[data-test='offer-title']")
        title = await title_el.inner_text() if title_el else ""
        rooms, area = self._parse_title(title)

        # Price
        price_el = await item.query_selector("[data-test='offer-price']")
        price_text = await price_el.inner_text() if price_el else "0"
        price = self._parse_price(price_text)

        # Address
        address_el = await item.query_selector("[data-test='offer-geo']")
        address = await address_el.inner_text() if address_el else ""

        # Metro
        metro_el = await item.query_selector("[data-test='offer-metro']")
        metro_station = None
        metro_distance = None
        if metro_el:
            metro_text = await metro_el.inner_text()
            metro_station, metro_distance = self._parse_metro(metro_text)

        # Floor info
        floor_el = await item.query_selector("[data-test='offer-floor']")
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
        """Extract offer ID from Yandex URL."""
        match = re.search(r"/offer/(\d+)", url)
        return match.group(1) if match else url

    def _parse_price(self, text: str) -> int:
        """Parse price from text."""
        digits = re.sub(r"[^\d]", "", text)
        return int(digits) if digits else 0

    def _parse_title(self, title: str) -> tuple[int | None, float | None]:
        """Parse rooms and area from Yandex title."""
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
        """Parse metro station and time."""
        station = text.strip()
        distance = None

        dist_match = re.search(r"(\d+)\s*мин", text)
        if dist_match:
            distance = int(dist_match.group(1))
            station = re.sub(r"(\d+)\s*мин.*", "", text).strip()

        return station if station else None, distance

    def _parse_floor(self, text: str) -> tuple[int | None, int | None]:
        """Parse floor from text like '5 из 9'"""
        match = re.search(r"(\d+)\s*из\s*(\d+)", text)
        if match:
            return int(match.group(1)), int(match.group(2))
        return None, None
