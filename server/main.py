from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from pathlib import Path
import uvicorn
import json

app = FastAPI(title="Better Leisure Centres Map")

STATIC_DIR = Path(__file__).parent / "static"
DATA_DIR = Path(__file__).parent.parent / "scraper" / "data"
CENTRES_FILE = DATA_DIR / "centres.json"

# Mount static files
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/")
async def root():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/centres")
async def get_centres():
    if not CENTRES_FILE.exists():
        return JSONResponse({"centres": []})

    with open(CENTRES_FILE, "r") as f:
        centres = json.load(f)

    return JSONResponse(centres)


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=3000)
