from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(title="Let's Play")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "templates")

DEMO_ACTIVITIES = [
    {
        "id": 1,
        "title": "Siatkówka — brakuje 1 osoby",
        "category": "siatkówka",
        "level": "średni",
        "is_free": True,
        "lat": 52.2297,
        "lng": 21.0122,
        "place": "Warszawa, boisko Agrykola",
    },
    {
        "id": 2,
        "title": "Wspólna przejażdżka rowerowa",
        "category": "rower",
        "level": "open",
        "is_free": True,
        "lat": 50.0647,
        "lng": 19.9450,
        "place": "Kraków, Błonia",
    },
    {
        "id": 3,
        "title": "Football 5v5",
        "category": "football",
        "level": "początkujący",
        "is_free": False,
        "lat": 51.1079,
        "lng": 17.0385,
        "place": "Wrocław, orlik",
    },
    {
        "id": 4,
        "title": "Bieganie w parku",
        "category": "bieganie",
        "level": "open",
        "is_free": True,
        "lat": 54.3520,
        "lng": 18.6466,
        "place": "Gdańsk, Park Oliwski",
    },
    {
        "id": 5,
        "title": "Badminton — szukam partnera",
        "category": "badminton",
        "level": "średni",
        "is_free": False,
        "lat": 52.4064,
        "lng": 16.9252,
        "place": "Poznań, hala",
    },
]


@app.get("/", response_class=HTMLResponse)
async def map_home(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(
        request,
        "map.html",
        {"activities": DEMO_ACTIVITIES},
    )