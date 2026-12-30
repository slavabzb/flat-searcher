from abc import ABC, abstractmethod

from playwright.async_api import Browser, BrowserContext

from app.schemas.flat import FlatCreate
from app.schemas.search import SearchCriteria


class BaseScraper(ABC):
    """Base class for all realty site scrapers."""

    name: str = "base"
    base_url: str = ""

    def __init__(self, cookies: list[dict] | None = None):
        self.cookies = cookies or []
        self.context: BrowserContext | None = None

    async def setup(self, browser: Browser) -> None:
        """Set up browser context with cookies."""
        self.context = await browser.new_context()
        if self.cookies:
            await self.context.add_cookies(self.cookies)

    async def teardown(self) -> None:
        """Clean up browser context."""
        if self.context:
            await self.context.close()

    @abstractmethod
    async def search(self, criteria: SearchCriteria) -> list[FlatCreate]:
        """
        Search for flats matching the given criteria.

        Args:
            criteria: Search criteria from user

        Returns:
            List of flats found
        """
        pass

    @abstractmethod
    def build_search_url(self, criteria: SearchCriteria) -> str:
        """Build the search URL for this site based on criteria."""
        pass

    def is_configured(self) -> bool:
        """Check if scraper has required cookies configured."""
        return len(self.cookies) > 0
