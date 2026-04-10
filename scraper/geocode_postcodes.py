"""Geocoder module for converting UK postcodes to latitude/longitude coordinates.

Uses the free postcodes.io API for geocoding.
- Single postcode: GET https://postcodes.io/postcodes/{postcode}
- Batch geocoding: POST https://postcodes.io/postcodes
"""

import json
import os
import requests

# Constants
POSTCODES_IO_BASE_URL = "https://postcodes.io"
SINGLE_POSTCODE_URL = f"{POSTCODES_IO_BASE_URL}/postcodes/"
BATCH_POSTCODE_URL = f"{POSTCODES_IO_BASE_URL}/postcodes"
BATCH_SIZE = 100
TIMEOUT = 30

# Data directory for centres file
DATA_DIR = os.path.join(os.path.dirname(__file__), 'data')
CENTRES_FILE = os.path.join(DATA_DIR, 'centres.json')


def geocode_postcode(postcode: str) -> tuple[float, float] | None:
    """
    Geocode a single UK postcode using the postcodes.io API.

    Args:
        postcode: UK postcode string (e.g., "M8 5UF", "SW1A 1AA")

    Returns:
        Tuple of (latitude, longitude) on success, None on error
    """
    if not postcode or not isinstance(postcode, str):
        return None

    # Clean and normalize postcode
    clean_postcode = postcode.strip().upper()
    if not clean_postcode:
        return None

    try:
        url = f"{SINGLE_POSTCODE_URL}{clean_postcode}"
        response = requests.get(url, timeout=TIMEOUT)
        response.raise_for_status()

        data = response.json()
        result = data.get("result")

        if result is None:
            return None

        latitude = result.get("latitude")
        longitude = result.get("longitude")

        if latitude is None or longitude is None:
            return None

        return (float(latitude), float(longitude))

    except (requests.RequestException, json.JSONDecodeError, KeyError, ValueError):
        return None


def geocode_batch(postcodes: list[str], batch_size: int = 100) -> dict[str, tuple[float, float]]:
    """
    Geocode a batch of UK postcodes using the postcodes.io API.

    Args:
        postcodes: List of UK postcode strings
        batch_size: Maximum number of postcodes per batch request (default 100)

    Returns:
        Dict mapping postcode (uppercase) -> (latitude, longitude)
        Invalid postcodes are excluded from the result.
    """
    if not postcodes:
        return {}

    # Clean and normalize postcodes
    clean_postcodes = [p.strip().upper() for p in postcodes if p and isinstance(p, str)]
    if not clean_postcodes:
        return {}

    results = {}

    # Process in batches
    for i in range(0, len(clean_postcodes), batch_size):
        batch = clean_postcodes[i:i + batch_size]

        try:
            response = requests.post(
                BATCH_POSTCODE_URL,
                json={"postcodes": batch},
                timeout=TIMEOUT
            )
            response.raise_for_status()

            data = response.json()
            results_list = data.get("result", [])

            for item in results_list:
                if item is not None and item.get("result") is not None:
                    postcode = item.get("query", "").upper()
                    result = item["result"]
                    latitude = result.get("latitude")
                    longitude = result.get("longitude")

                    if postcode and latitude is not None and longitude is not None:
                        results[postcode] = (float(latitude), float(longitude))

        except (requests.RequestException, json.JSONDecodeError, KeyError, ValueError):
            # Continue with remaining batches even if one fails
            continue

    return results


def geocode_all_centres(centres: list[dict]) -> list[dict]:
    """
    Geocode all centres from the centres.json file.

    Extracts postcodes from all centres, batch geocodes them,
    adds latitude/longitude to each centre, and saves back to JSON.

    Args:
        centres: List of centre dicts (if empty, loads from centres.json)

    Returns:
        List of geocoded centre dicts with latitude/longitude added
    """
    # Load centres from file if not provided
    if not centres:
        try:
            with open(CENTRES_FILE, 'r', encoding='utf-8') as f:
                centres = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return []

    if not centres:
        return []

    # Extract all postcodes
    postcodes = []
    for centre in centres:
        postcode = centre.get("postcode", "").strip()
        if postcode:
            postcodes.append(postcode)

    # Batch geocode all postcodes
    geocoded = geocode_batch(postcodes)

    # Add coordinates to each centre
    geocoded_centres = []
    for centre in centres:
        centre_copy = centre.copy()
        postcode = centre.get("postcode", "").strip().upper()

        if postcode in geocoded:
            lat, lon = geocoded[postcode]
            centre_copy["latitude"] = lat
            centre_copy["longitude"] = lon
        else:
            # No coordinates found for this postcode
            centre_copy["latitude"] = None
            centre_copy["longitude"] = None

        geocoded_centres.append(centre_copy)

    # Save updated centres back to file
    _save_centres(geocoded_centres)

    return geocoded_centres


def _save_centres(centres: list[dict]) -> None:
    """
    Save centres to JSON file.

    Args:
        centres: List of centre detail dicts
    """
    # Ensure data directory exists
    os.makedirs(DATA_DIR, exist_ok=True)

    try:
        with open(CENTRES_FILE, 'w', encoding='utf-8') as f:
            json.dump(centres, f, indent=2, ensure_ascii=False)
    except Exception as e:
        print(f"Failed to save centres: {e}")
