import requests
from bs4 import BeautifulSoup
import csv
import json
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class ScrapeResult:
    url: str
    total_items: int = 0
    data: list[dict] = field(default_factory=list)
    error: Optional[str] = None


class WebScraperBase:
    HEADERS = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        )
    }

    def __init__(self, timeout: int = 30):
        self.session = requests.Session()
        self.session.headers.update(self.HEADERS)
        self.timeout = timeout

    def fetch_html(self, url: str) -> str:
        resp = self.session.get(url, timeout=self.timeout)
        resp.raise_for_status()
        resp.encoding = resp.apparent_encoding
        return resp.text

    def _req(self, url: str, timeout: Optional[int] = None) -> Optional[requests.Response]:
        try:
            return self.session.get(url, timeout=timeout or min(self.timeout, 8))
        except requests.RequestException:
            return None

    def _add(self, data: list, cat: str, typ: str, val: str, extra: str = ""):
        if val:
            data.append({"category": cat, "type": typ, "value": val, "extra": extra})

    def scrape(self, url: str, selector: str, attribute: Optional[str] = None) -> ScrapeResult:
        result = ScrapeResult(url=url)
        try:
            html = self.fetch_html(url)
            soup = BeautifulSoup(html, "html.parser")
            for el in soup.select(selector):
                val = el.get(attribute, "").strip() if attribute else el.get_text(strip=True)
                if val:
                    result.data.append({"text": val})
            result.total_items = len(result.data)
        except Exception as e:
            result.error = str(e)
        return result

    def scrape_table(self, url: str, table_selector: str) -> ScrapeResult:
        result = ScrapeResult(url=url)
        try:
            html = self.fetch_html(url)
            soup = BeautifulSoup(html, "html.parser")
            table = soup.select_one(table_selector)
            if not table:
                result.error = f"Table '{table_selector}' not found"
                return result
            headers = []
            thead = table.select_one("thead")
            if thead:
                headers = [th.get_text(strip=True) for th in thead.select("th")]
            else:
                first_row = table.select_one("tr")
                if first_row:
                    headers = [th.get_text(strip=True) for th in first_row.select("th, td")]
            rows = table.select("tbody tr") if table.select_one("tbody") else table.select("tr")[1:]
            for row in rows:
                cells = [td.get_text(strip=True) for td in row.select("td")]
                if cells:
                    if headers and len(cells) == len(headers):
                        result.data.append(dict(zip(headers, cells)))
                    else:
                        result.data.append({f"col{i}": v for i, v in enumerate(cells)})
            result.total_items = len(result.data)
        except Exception as e:
            result.error = str(e)
        return result

    def scrape_multiple(self, url: str, selectors: dict[str, str]) -> ScrapeResult:
        result = ScrapeResult(url=url)
        try:
            html = self.fetch_html(url)
            soup = BeautifulSoup(html, "html.parser")
            for key, selector in selectors.items():
                result.data.append({key: [el.get_text(strip=True) for el in soup.select(selector)]})
                result.total_items = max(result.total_items, len(result.data[-1][key]))
        except Exception as e:
            result.error = str(e)
        return result

    def export_csv(self, data: list[dict], filepath: str | Path) -> None:
        if not data:
            raise ValueError("No data to export")
        filepath = Path(filepath)
        with open(filepath, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=data[0].keys())
            writer.writeheader()
            writer.writerows(data)

    def export_json(self, data: list[dict], filepath: str | Path) -> None:
        filepath = Path(filepath)
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
