import requests
from bs4 import BeautifulSoup
import csv
import json
from pathlib import Path
import random
import time
from config import AppConfig
from utils.logger import setup_logger

logger = setup_logger("web_scraper", "web_scraper.log")

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/121.0",
]

class WebScraper:
    def __init__(self):
        conf = AppConfig.get("web_scraper", {})
        self.output_dir = Path(conf.get("output_dir", "./logs/scraper_data"))
        self.rate_limit = conf.get("rate_limit_seconds", 2)
        self.retries = conf.get("retries", 3)
        self.timeout = conf.get("timeout", 10)
        self.proxies = conf.get("proxies", []) # Simple proxy rotation support list
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def fetch(self, url):
        """Fetch HTML content with anti-detection headers."""
        headers = {
            "User-Agent": random.choice(USER_AGENTS),
            "Accept-Language": "en-US,en;q=0.9",
        }
        
        proxy = {"http": random.choice(self.proxies), "https": random.choice(self.proxies)} if self.proxies else None

        for attempt in range(self.retries):
            try:
                time.sleep(self.rate_limit) # rate limiting
                response = requests.get(url, headers=headers, proxies=proxy, timeout=self.timeout)
                response.raise_for_status()
                logger.info(f"Successfully fetched {url}")
                return response.text
            except requests.RequestException as e:
                logger.warning(f"Attempt {attempt + 1} failed for {url}: {e}")
                time.sleep(self.rate_limit * 2) # exponential backoff basic
        
        logger.error(f"Failed to fetch {url} after {self.retries} attempts.")
        return None

    def parse(self, html_content, parse_rules):
        """Parse HTML using BeautifulSoup and specific rules...
           Since websites differ, parse_rules can be a callback or simple selectors.
        """
        if not html_content:
            return []
            
        soup = BeautifulSoup(html_content, 'html.parser')
        results = []
        
        # very basic generic parsing for example
        # assume parse_rules is a dict like {'title': 'h2.story-title', 'link': 'a.story-link'}
        # This implementation expects standard lists of homogeneous elements as a demo
        return []

    def export_data(self, data, filename, fmt="csv"):
        if not data:
            logger.info("No data to export.")
            return

        filepath = self.output_dir / filename
        try:
            if fmt == "csv":
                keys = data[0].keys()
                with open(filepath, 'w', newline='', encoding='utf-8') as f:
                    dict_writer = csv.DictWriter(f, fieldnames=keys)
                    dict_writer.writeheader()
                    dict_writer.writerows(data)
            elif fmt == "json":
                with open(filepath, 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=4)
            logger.info(f"Data exported successfully to {filepath}")
        except Exception as e:
            logger.error(f"Failed to export data: {e}")
