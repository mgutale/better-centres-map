"""Scraper module for fetching area pages from better.org.uk"""

import logging
import requests
from bs4 import BeautifulSoup
import time

# Constants
TIMEOUT = 30
RATE_LIMIT_SECONDS = 1
KNOWN_CITIES = ['london', 'manchester', 'birmingham', 'leeds', 'sheffield', 'bristol', 'liverpool', 'newcastle', 'nottingham', 'cardiff', 'glasgow', 'edinburgh']

BASE_URL = "https://www.better.org.uk"
LEISURE_CENTRES_URL = f"{BASE_URL}/leisure-centres"
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"


def fetch_page(url: str) -> str:
    """
    Fetch HTML content from URL.

    Args:
        url: The URL to fetch

    Returns:
        HTML content as string, or empty string on error
    """
    try:
        headers = {"User-Agent": USER_AGENT}
        response = requests.get(url, headers=headers, timeout=TIMEOUT)
        response.raise_for_status()
        return response.text
    except requests.RequestException as e:
        logging.warning(f"Failed to fetch {url}: {e}")
        return ""


def extract_area_urls(html: str) -> list[str]:
    """
    Parse HTML to find links to individual leisure centre area pages.

    Args:
        html: HTML content to parse

    Returns:
        List of area page URLs (e.g., /leisure-centre/manchester)
    """
    soup = BeautifulSoup(html, 'lxml')
    area_urls = []

    # Find all links that match the pattern /leisure-centre/{area-name}
    for link in soup.find_all('a', href=True):
        href = link['href']
        # Match URLs like /leisure-centre/{area-name}
        if href.startswith('/leisure-centre/') and href.count('/') == 2:
            # Extract the area name part
            area_name = href.split('/')[-1]
            # Only include if it looks like a valid area (not a specific centre)
            # Area pages typically have simple names like 'manchester', 'london'
            if area_name and ('-' not in area_name or area_name in KNOWN_CITIES):
                if href not in area_urls:
                    area_urls.append(href)

    return area_urls


def get_all_areas() -> list[str]:
    """
    Fetch the main leisure centres page and extract all geographic area URLs.

    Returns:
        List of area page URLs
    """
    html = fetch_page(LEISURE_CENTRES_URL)
    if not html:
        return []

    # Rate limit: wait after request
    time.sleep(RATE_LIMIT_SECONDS)

    return extract_area_urls(html)
