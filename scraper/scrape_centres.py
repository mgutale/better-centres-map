"""Scraper module for fetching area pages from better.org.uk"""

import logging
import requests
from bs4 import BeautifulSoup
import time
import json
import os
import re

# Constants
TIMEOUT = 30
RATE_LIMIT_SECONDS = 1
KNOWN_CITIES = ['london', 'manchester', 'birmingham', 'leeds', 'sheffield', 'bristol', 'liverpool', 'newcastle', 'nottingham', 'cardiff', 'glasgow', 'edinburgh']

BASE_URL = "https://www.better.org.uk"
LEISURE_CENTRES_URL = f"{BASE_URL}/leisure-centres"
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"

# Data directory for saving centres
DATA_DIR = os.path.join(os.path.dirname(__file__), 'data')
CENTRES_FILE = os.path.join(DATA_DIR, 'centres.json')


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


def extract_centre_details(html: str) -> dict:
    """
    Parse centre page HTML and extract detailed information.

    Args:
        html: HTML content from centre page

    Returns:
        Dict with keys: name, address, postcode, phone, facilities
    """
    soup = BeautifulSoup(html, 'lxml')

    # Extract name from h1 tag
    name = ""
    h1 = soup.find('h1')
    if h1:
        name = h1.get_text(strip=True)

    # Extract address - look for address block
    address = ""
    address_div = soup.find('div', class_='address')
    if address_div:
        address = address_div.get_text(separator=' ', strip=True)
    else:
        # Try other common address patterns
        address_elements = soup.find_all(['address', 'div', 'p'], class_=re.compile(r'address|location', re.I))
        if address_elements:
            address = address_elements[0].get_text(separator=' ', strip=True)

    # Extract postcode - look for UK postcode pattern
    postcode = ""
    # UK postcode pattern: 1-2 letters, 1-2 digits, optional letter, space, digit, 2 letters
    postcode_pattern = re.compile(r'\b([A-Z]{1,2}\d{1,2}[A-Z]?\s?\d[A-Z]{2})\b', re.I)
    postcode_match = postcode_pattern.search(address) if address else None
    if postcode_match:
        postcode = postcode_match.group(1).upper()
    else:
        # Try to find postcode in page
        all_text = soup.get_text()
        postcode_match = postcode_pattern.search(all_text)
        if postcode_match:
            postcode = postcode_match.group(1).upper()

    # Extract phone from tel: link
    phone = ""
    tel_link = soup.find('a', href=lambda h: h and h.startswith('tel:'))
    if tel_link:
        phone = tel_link.get_text(strip=True)
        if not phone:
            # If no text, extract from href
            href = tel_link.get('href', '')
            phone = href.replace('tel:', '').strip()

    # Extract facilities from list items
    facilities = []
    facilities_list = soup.find('ul', class_=re.compile(r'facilities|amenities|features', re.I))
    if facilities_list:
        for li in facilities_list.find_all('li'):
            facility = li.get_text(strip=True)
            if facility:
                facilities.append(facility)
    else:
        # Try to find facilities by other patterns
        for li in soup.find_all('li'):
            text = li.get_text(strip=True)
            # Check if it looks like a facility name
            if text and len(text) > 2 and len(text) < 100:
                # Avoid navigation items and other non-facility text
                if not any(x in text.lower() for x in ['home', 'contact', 'about', 'login', 'sign']):
                    # Look for parent container hints
                    parent = li.parent
                    if parent and parent.get('class'):
                        parent_class = ' '.join(parent.get('class', []))
                        if 'facilit' in parent_class.lower() or 'amenit' in parent_class.lower():
                            facilities.append(text)

    return {
        "name": name,
        "address": address,
        "postcode": postcode,
        "phone": phone,
        "facilities": facilities
    }


def scrape_centre(url: str) -> dict | None:
    """
    Fetch centre page URL and extract details.

    Args:
        url: Centre page URL

    Returns:
        Dict with centre details, or None on error
    """
    try:
        # Fetch the page
        html = fetch_page(url)
        if not html:
            return None

        # Rate limit: wait after request
        time.sleep(RATE_LIMIT_SECONDS)

        # Extract details
        return extract_centre_details(html)
    except Exception as e:
        logging.warning(f"Failed to scrape centre {url}: {e}")
        return None


def scrape_all_centres(area_urls: list[str]) -> list[dict]:
    """
    Scrape all centre details from area URLs.

    Args:
        area_urls: List of area page URLs

    Returns:
        List of centre detail dicts
    """
    all_centres = []

    # Ensure data directory exists
    os.makedirs(DATA_DIR, exist_ok=True)

    for area_url in area_urls:
        # Build full URL if relative
        if area_url.startswith('/'):
            area_url = f"{BASE_URL}{area_url}"

        logging.info(f"Processing area: {area_url}")

        # Fetch area page
        html = fetch_page(area_url)
        if not html:
            continue

        # Rate limit
        time.sleep(RATE_LIMIT_SECONDS)

        # Extract centre URLs from area page
        soup = BeautifulSoup(html, 'lxml')
        centre_urls = []
        for link in soup.find_all('a', href=True):
            href = link['href']
            # Match centre URLs: /leisure-centre/{area}/{centre-name}
            if href.startswith('/leisure-centre/') and href.count('/') >= 3:
                full_url = f"{BASE_URL}{href}" if href.startswith('/') else href
                if full_url not in centre_urls:
                    centre_urls.append(full_url)

        # Scrape each centre
        for centre_url in centre_urls:
            logging.info(f"Scraping centre: {centre_url}")
            centre_details = scrape_centre(centre_url)
            if centre_details:
                centre_details['url'] = centre_url
                all_centres.append(centre_details)

                # Save progress periodically
                if len(all_centres) % 5 == 0:
                    _save_centres(all_centres)

    # Final save
    _save_centres(all_centres)

    return all_centres


def _save_centres(centres: list[dict]) -> None:
    """
    Save centres to JSON file.

    Args:
        centres: List of centre detail dicts
    """
    try:
        with open(CENTRES_FILE, 'w', encoding='utf-8') as f:
            json.dump(centres, f, indent=2, ensure_ascii=False)
        logging.info(f"Saved {len(centres)} centres to {CENTRES_FILE}")
    except Exception as e:
        logging.error(f"Failed to save centres: {e}")
