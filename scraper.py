"""
WebScraper — Penetration Testing Reconnaissance Suite
Combines base scraping, network utilities, and full auto recon.

Usage:
    from scraper import WebScraper, ScrapeResult
    s = WebScraper()
    result = s.scrape_auto("https://target.com")
"""

from scraper_core import WebScraperBase, ScrapeResult
from scraper_recon import ReconMixin


class WebScraper(WebScraperBase, ReconMixin):
    """Full-featured web scraper with recon capabilities."""
    pass


__all__ = ["WebScraper", "ScrapeResult"]
