from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from pathlib import Path
import uvicorn
import json
import os

app = FastAPI(title="Better Leisure Centres Map")

STATIC_DIR = Path(__file__).parent / "static"
DATA_DIR = Path(__file__).parent.parent / "scraper" / "data"
CENTRES_FILE = DATA_DIR / "centres.json"

# Mount static files
if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/")
async def root() -> HTMLResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/centres")
async def get_centres() -> JSONResponse:
    if not CENTRES_FILE.exists():
        return JSONResponse({"centres": []})
    try:
        with open(CENTRES_FILE, "r") as f:
            centres = json.load(f)
    except json.JSONDecodeError:
        return JSONResponse({"error": "Invalid centres.json"}, status_code=500)
    return JSONResponse(centres)


HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "3000"))

if __name__ == "__main__":
    uvicorn.run(app, host=HOST, port=PORT)
