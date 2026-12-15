
from abc import ABC, abstractmethod

from app.modules.scraper.schemas import ScrapedJob


class BaseScraper(ABC):
    """Base contract for all scraper adapters."""

    @abstractmethod
    async def scrape(self, **kwargs) -> list[ScrapedJob]:
        """
        Execute scraping process.

        Returns:
            A list of normalized ScrapedJob objects.
        """
        raise NotImplementedError
