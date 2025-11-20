# scraper_interface.py

from abc import ABC, abstractmethod
from typing import Any


class BaseScraper(ABC):
    """
    Interface (abstract base class) for all scrapers.
    Ensures consistent structure across your scraping modules.
    """

    @abstractmethod
    def configure(self, **kwargs) -> None:
        """Configure scraper (proxy, headers, urls, etc.)"""
        pass

    @abstractmethod
    def login(self) -> bool:
        """Login to the target website if needed."""
        pass

    @abstractmethod
    def scrape(self, *args, **kwargs) -> Any:
        """Perform scraping and return structured data."""
        pass

    @abstractmethod
    def get_session(self):
        """Return the underlying HTTP session (requests, aiohttp, etc.)"""
        pass
