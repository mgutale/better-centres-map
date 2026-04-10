# Better Centres Map

Interactive map displaying Better leisure centres across the UK. Find gyms, pools, sports halls, and more near you.

![Better Centres Map](https://img.shields.io/badge/version-1.0.0-green.svg)
![Python](https://img.shields.io/badge/python-3.8+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)

## Features

- **Interactive Map**: Browse all Better leisure centres on an interactive Leaflet map
- **Search & Filter**: Search by name, address, or postcode; filter by city/borough
- **Marker Clustering**: Nearby centres are grouped into clusters for easier navigation
- **Centre Details**: View facilities, address, and contact information for each centre
- **Export Data**: Download all centre data as a CSV file
- **Responsive Design**: Works on desktop, tablet, and mobile devices

## Quick Start

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Git

### Installation

1. **Clone the repository**

```bash
git clone https://github.com/YOUR_USERNAME/better-centres-map.git
cd better-centres-map
```

2. **Create and activate a virtual environment**

```bash
python -m venv venv

# On Linux/macOS:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

3. **Install dependencies**

```bash
pip install -r requirements.txt
```

4. **Scrape centre data** (optional - pre-scraped data included)

```bash
python scraper/scrape_centres.py
```

This fetches all centres from better.org.uk and saves to `scraper/data/centres.json`. Takes ~10-15 minutes for full scrape.

5. **Geocode postcodes** (optional - pre-geocoded data included)

```bash
python scraper/geocode_postcodes.py
```

This converts postcodes to latitude/longitude coordinates using the free postcodes.io API.

6. **Run the server**

```bash
python server/main.py
```

7. **Open in browser**

Visit [http://localhost:3000](http://localhost:3000)

## Project Structure

```
better-centres-map/
├── scraper/
│   ├── scrape_centres.py      # Scrape centres from better.org.uk
│   ├── geocode_postcodes.py   # Convert postcodes to coordinates
│   └── data/
│       └── centres.json       # Centre data with coordinates
├── server/
│   ├── main.py                # FastAPI server
│   └── static/
│       ├── index.html         # Main page
│       ├── style.css          # Brand-aligned styling
│       └── app.js             # Map application logic
├── requirements.txt           # Python dependencies
├── .gitignore                 # Git ignore rules
└── README.md                  # This file
```

## API Endpoints

| Endpoint | Description |
|----------|-------------|
| `GET /` | Serve main page |
| `GET /centres` | Return centre data as JSON |
| `GET /static/*` | Static assets (CSS, JS) |

## Technologies

- **Backend**: FastAPI, uvicorn
- **Scraping**: requests, BeautifulSoup4, lxml
- **Geocoding**: postcodes.io API (free, no API key required)
- **Frontend**: Leaflet.js, Leaflet.MarkerCluster, vanilla JavaScript
- **Design**: Space Grotesk + Inter fonts, brand-aligned green palette
- **Map Tiles**: CartoDB Positron (light theme)

## Data Sources

- **Centre data**: [better.org.uk](https://www.better.org.uk/leisure-centres)
- **Postcode geocoding**: [postcodes.io](https://postcodes.io/) (free API)
- **Map tiles**: [CartoDB](https://carto.com/)

## Usage

### Searching

Use the search bar to find centres by:
- Centre name (e.g., "Hendon")
- Address (e.g., "Marble Drive")
- Postcode (e.g., "NW2 1XQ")

### Filtering by City

Use the dropdown to filter centres by city/borough. The map and list update automatically.

### Exporting Data

Click "Export CSV" to download all centre data including:
- Name, City, Region
- Address, Postcode, Phone
- Latitude, Longitude
- Facilities
- URL

### Map Interactions

- **Click a marker**: View centre details in a popup
- **Click a cluster**: Zoom in to see individual centres
- **Click a list item**: Fly to the centre on the map
- **Drag/zoom**: Navigate the map manually

## Sample Data

The project includes pre-scraped data for 258 centres across the UK with:
- Accurate facility information for each centre
- Geocoded coordinates (97% coverage)
- City and region information

## Customization

### Changing the Theme

Edit `server/static/style.css` to customize colors:

```css
:root {
    --brand-green-500: #42b86a;  /* Primary brand color */
    --brand-green-600: #339955;
    /* ... other variables */
}
```

### Adding More Centres

Re-run the scraper to fetch updated data:

```bash
python scraper/scrape_centres.py
python scraper/geocode_postcodes.py
```

## Troubleshooting

### Port 3000 already in use

```bash
# Kill the process using port 3000
lsof -ti:3000 | xargs kill -9

# Or change the port in server/main.py
```

### Centres not showing on map

1. Check browser console for errors
2. Verify `scraper/data/centres.json` exists and has data
3. Re-run geocoding: `python scraper/geocode_postcodes.py`

### Geocoding fails

The postcodes.io API is free but rate-limited. If geocoding fails:
- Wait a few minutes and retry
- Some postcodes may not exist in the database (97% success rate typical)

## License

MIT License - see LICENSE file for details

## Credits

- Centre data courtesy of [Better](https://www.better.org.uk/)
- Map tiles by [CartoDB](https://carto.com/)
- Geocoding by [postcodes.io](https://postcodes.io/)

## Disclaimer

This project is for educational and personal use only. It is not affiliated with or endorsed by Better. Centre data should be verified with the official source before use.
