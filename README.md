# Better Leisure Centres Map

Interactive map displaying Better leisure centres across the UK.

## Features

- Map view of all Better leisure centres
- Search and filter centres by name, address, or postcode
- Click markers for centre details (name, address, facilities)
- Responsive design for mobile and desktop

## Quick Start

### Prerequisites

- Python 3.8+
- pip

### Installation

```bash
cd better-centres-map
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Scrape Centre Data

```bash
python scraper/scrape_centres.py
```

This fetches all centres from better.org.uk and saves to `scraper/data/centres.json`.

### Geocode Postcodes

```bash
python scraper/geocode_postcodes.py
```

This converts postcodes to latitude/longitude coordinates using postcodes.io API.

### Run Server

```bash
python server/main.py
```

Access the map at http://localhost:3000

For remote access, the server binds to 0.0.0.0:3000. Configure port forwarding on your router to access from external networks.

## Project Structure

```
better-centres-map/
├── scraper/
│   ├── scrape_centres.py      # Scrape centres from better.org.uk
│   ├── geocode_postcodes.py   # Convert postcodes to coordinates
│   └── data/
│       └── centres.json       # Generated centre data
├── server/
│   ├── main.py                # FastAPI server
│   └── static/
│       ├── index.html         # Main page
│       ├── style.css          # Navy/lime theme
│       └── app.js             # Map application
├── requirements.txt
└── README.md
```

## API Endpoints

- `GET /` - Serve main page
- `GET /centres` - Return centre data as JSON
- `GET /static/*` - Static assets (CSS, JS)

## Technologies

- **Backend:** FastAPI, uvicorn
- **Scraping:** requests, BeautifulSoup4, lxml
- **Geocoding:** postcodes.io API
- **Frontend:** Leaflet.js, vanilla JavaScript
- **Design:** Space Grotesk + Inter fonts, navy/lime theme

## Data Sources

- Centre data: https://www.better.org.uk/leisure-centres
- Postcode geocoding: https://postcodes.io/ (free, no API key)
- Map tiles: CartoDB Dark Matter via Leaflet

## License

MIT
