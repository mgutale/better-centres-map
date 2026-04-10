"""Tests for the scraper module - Task 2: Fetch Area Pages"""

import pytest
from scrape_centres import fetch_page, extract_area_urls, get_all_areas


class TestFetchPage:
    """Tests for fetch_page function"""

    def test_fetch_page_returns_html_string(self):
        """fetch_page should return HTML content as a string"""
        # Test with a known URL - using httpbin for testing
        url = "https://httpbin.org/html"
        result = fetch_page(url)
        assert isinstance(result, str)
        assert len(result) > 0

    def test_fetch_page_handles_errors_gracefully(self):
        """fetch_page should handle errors gracefully and return empty string"""
        # Test with invalid URL
        url = "http://invalid-url-that-does-not-exist-12345.com"
        result = fetch_page(url)
        assert result == ""

    def test_fetch_page_with_empty_response(self):
        """fetch_page should handle empty responses"""
        url = "https://httpbin.org/status/404"
        result = fetch_page(url)
        # Should return empty string for error status codes
        assert isinstance(result, str)


class TestExtractAreaUrls:
    """Tests for extract_area_urls function"""

    def test_extract_area_urls_finds_leisure_centre_links(self):
        """extract_area_urls should find links to leisure centre area pages"""
        html = """
        <html>
            <body>
                <a href="/leisure-centre/manchester">Manchester</a>
                <a href="/leisure-centre/london">London</a>
                <a href="/leisure-centre/birmingham">Birmingham</a>
                <a href="/other-page">Other</a>
            </body>
        </html>
        """
        result = extract_area_urls(html)
        assert isinstance(result, list)
        assert "/leisure-centre/manchester" in result
        assert "/leisure-centre/london" in result
        assert "/leisure-centre/birmingham" in result
        assert "/other-page" not in result

    def test_extract_area_urls_returns_list(self):
        """extract_area_urls should return a list of strings"""
        html = '<a href="/leisure-centre/test">Test</a>'
        result = extract_area_urls(html)
        assert isinstance(result, list)
        for url in result:
            assert isinstance(url, str)

    def test_extract_area_urls_with_no_matches(self):
        """extract_area_urls should return empty list when no matches found"""
        html = "<html><body>No links here</body></html>"
        result = extract_area_urls(html)
        assert result == []


class TestGetAllAreas:
    """Tests for get_all_areas function"""

    def test_get_all_areas_returns_non_empty_list(self):
        """get_all_areas should return a non-empty list of area URLs"""
        result = get_all_areas()
        assert isinstance(result, list)
        assert len(result) > 0

    def test_get_all_areas_returns_valid_urls(self):
        """get_all_areas should return valid URL strings"""
        result = get_all_areas()
        for url in result:
            assert isinstance(url, str)
            assert url.startswith("/leisure-centre/") or url.startswith("https://")
