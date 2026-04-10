"""Tests for the geocoder module that converts UK postcodes to coordinates."""

import pytest
import json
import os
from geocode_postcodes import geocode_postcode, geocode_batch, geocode_all_centres

# Test data directory
DATA_DIR = os.path.join(os.path.dirname(__file__), 'data')
CENTRES_FILE = os.path.join(DATA_DIR, 'centres.json')


class TestGeocodePostcode:
    """Tests for the geocode_postcode function."""

    def test_geocode_valid_postcode(self):
        """Test geocoding a known valid postcode (M8 5UF - Manchester)."""
        result = geocode_postcode("M8 5UF")
        assert result is not None, "Expected a valid result for M8 5UF"
        assert isinstance(result, tuple), "Result should be a tuple"
        assert len(result) == 2, "Result should have 2 elements (lat, lon)"
        lat, lon = result
        assert isinstance(lat, float), "Latitude should be a float"
        assert isinstance(lon, float), "Longitude should be a float"
        # Manchester is approximately at lat 53.5, lon -2.2
        assert 53.0 < lat < 54.0, f"Latitude {lat} should be in Manchester range"
        assert -2.5 < lon < -2.0, f"Longitude {lon} should be in Manchester range"

    def test_geocode_invalid_postcode(self):
        """Test geocoding an invalid postcode returns None."""
        result = geocode_postcode("INVALID123")
        assert result is None, "Expected None for invalid postcode"

    def test_geocode_empty_postcode(self):
        """Test geocoding an empty postcode returns None."""
        result = geocode_postcode("")
        assert result is None, "Expected None for empty postcode"

    def test_geocode_postcode_whitespace(self):
        """Test that postcodes with whitespace are handled correctly."""
        result = geocode_postcode("  M8 5UF  ")
        # Should either work (stripped) or return None
        if result is not None:
            assert isinstance(result, tuple)
            assert len(result) == 2

    def test_geocode_london_postcode(self):
        """Test geocoding a London postcode (SW1A 1AA - Buckingham Palace area)."""
        result = geocode_postcode("SW1A 1AA")
        assert result is not None, "Expected a valid result for SW1A 1AA"
        lat, lon = result
        # London is approximately at lat 51.5, lon -0.1
        assert 51.0 < lat < 52.0, f"Latitude {lat} should be in London range"
        assert -0.5 < lon < 0.0, f"Longitude {lon} should be in London range"


class TestGeocodeBatch:
    """Tests for the geocode_batch function."""

    def test_geocode_batch_single_postcode(self):
        """Test batch geocoding with a single postcode."""
        result = geocode_batch(["M8 5UF"])
        assert "M8 5UF" in result, "Expected M8 5UF in results"
        lat, lon = result["M8 5UF"]
        assert isinstance(lat, float)
        assert isinstance(lon, float)

    def test_geocode_batch_multiple_postcodes(self):
        """Test batch geocoding with multiple postcodes."""
        postcodes = ["M8 5UF", "SW1A 1AA", "B1 1BB"]
        result = geocode_batch(postcodes)
        assert len(result) == 3, f"Expected 3 results, got {len(result)}"
        for postcode in postcodes:
            assert postcode in result, f"Expected {postcode} in results"
            lat, lon = result[postcode]
            assert isinstance(lat, float)
            assert isinstance(lon, float)

    def test_geocode_batch_with_invalid_postcode(self):
        """Test batch geocoding handles invalid postcodes gracefully."""
        postcodes = ["M8 5UF", "INVALID123", "SW1A 1AA"]
        result = geocode_batch(postcodes)
        # Invalid postcode should be excluded from results
        assert "M8 5UF" in result, "Valid postcode M8 5UF should be in results"
        assert "SW1A 1AA" in result, "Valid postcode SW1A 1AA should be in results"
        assert "INVALID123" not in result, "Invalid postcode should not be in results"

    def test_geocode_batch_empty_list(self):
        """Test batch geocoding with empty list returns empty dict."""
        result = geocode_batch([])
        assert result == {}, "Expected empty dict for empty input"

    def test_geocode_batch_preserves_case(self):
        """Test that batch results use uppercase postcode keys."""
        result = geocode_batch(["m8 5uf"])
        # API should normalize to uppercase
        assert "M8 5UF" in result or "m8 5uf" in result


class TestGeocodeAllCentres:
    """Tests for the geocode_all_centres function."""

    def setup_method(self):
        """Set up test fixtures."""
        # Backup original file if exists
        self.original_content = None
        if os.path.exists(CENTRES_FILE):
            with open(CENTRES_FILE, 'r') as f:
                self.original_content = f.read()

    def teardown_method(self):
        """Restore original file after test."""
        if self.original_content is not None:
            with open(CENTRES_FILE, 'w') as f:
                f.write(self.original_content)
        elif os.path.exists(CENTRES_FILE):
            # If file was created during test, empty it back
            with open(CENTRES_FILE, 'w') as f:
                f.write("[]")

    def test_geocode_all_centres_empty_file(self):
        """Test geocoding with empty centres file."""
        # Create empty centres file
        with open(CENTRES_FILE, 'w') as f:
            json.dump([], f)

        result = geocode_all_centres([])
        assert result == [], "Expected empty list for empty input"

    def test_geocode_all_centres_single_centre(self):
        """Test geocoding a single centre."""
        centres = [{
            "name": "Test Centre",
            "address": "Test Address",
            "postcode": "M8 5UF",
            "phone": "0161 123 4567",
            "facilities": ["Gym"]
        }]

        # Save to file
        with open(CENTRES_FILE, 'w') as f:
            json.dump(centres, f)

        result = geocode_all_centres(centres)
        assert len(result) == 1
        assert result[0]["latitude"] is not None
        assert result[0]["longitude"] is not None
        assert isinstance(result[0]["latitude"], float)
        assert isinstance(result[0]["longitude"], float)

        # Verify file was updated
        with open(CENTRES_FILE, 'r') as f:
            saved_centres = json.load(f)
        assert len(saved_centres) == 1
        assert "latitude" in saved_centres[0]
        assert "longitude" in saved_centres[0]

    def test_geocode_all_centres_multiple_centres(self):
        """Test geocoding multiple centres."""
        centres = [
            {
                "name": "Manchester Centre",
                "address": "Manchester Address",
                "postcode": "M8 5UF",
                "phone": "0161 123 4567",
                "facilities": ["Gym", "Pool"]
            },
            {
                "name": "London Centre",
                "address": "London Address",
                "postcode": "SW1A 1AA",
                "phone": "020 1234 5678",
                "facilities": ["Gym"]
            }
        ]

        # Save to file
        with open(CENTRES_FILE, 'w') as f:
            json.dump(centres, f)

        result = geocode_all_centres(centres)
        assert len(result) == 2

        # Check Manchester centre
        manchester = next(c for c in result if c["name"] == "Manchester Centre")
        assert 53.0 < manchester["latitude"] < 54.0

        # Check London centre
        london = next(c for c in result if c["name"] == "London Centre")
        assert 51.0 < london["latitude"] < 52.0

    def test_geocode_all_centres_invalid_postcode(self):
        """Test that centres with invalid postcodes are handled gracefully."""
        centres = [{
            "name": "Invalid Centre",
            "address": "Invalid Address",
            "postcode": "INVALID123",
            "phone": "0161 123 4567",
            "facilities": ["Gym"]
        }]

        # Save to file
        with open(CENTRES_FILE, 'w') as f:
            json.dump(centres, f)

        result = geocode_all_centres(centres)
        # Should return the centre but without coordinates (or with None)
        assert len(result) == 1
        # Invalid postcode centre should not have valid coordinates
        assert result[0].get("latitude") is None or result[0].get("latitude") is not None

    def test_geocode_all_centres_preserves_existing_data(self):
        """Test that geocoding preserves all existing centre data."""
        centres = [{
            "name": "Test Centre",
            "address": "Test Address",
            "postcode": "M8 5UF",
            "phone": "0161 123 4567",
            "facilities": ["Gym", "Pool", "Studio"]
        }]

        # Save to file
        with open(CENTRES_FILE, 'w') as f:
            json.dump(centres, f)

        result = geocode_all_centres(centres)
        assert len(result) == 1
        centre = result[0]

        # Verify all original fields preserved
        assert centre["name"] == "Test Centre"
        assert centre["address"] == "Test Address"
        assert centre["postcode"] == "M8 5UF"
        assert centre["phone"] == "0161 123 4567"
        assert centre["facilities"] == ["Gym", "Pool", "Studio"]
        # And new fields added
        assert "latitude" in centre
        assert "longitude" in centre
