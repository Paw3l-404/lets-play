from pathlib import Path

from fastapi import Depends, FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from database import Base, engine, get_db
from models import Activity

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(title="Let's Play")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "templates")

DEMO_ACTIVITIES = [
    {
        "title": "Siatkówka — brakuje 1 osoby",
        "category": "siatkówka",
        "level": "średni",
        "is_free": True,
        "lat": 52.2297,
        "lng": 21.0122,
        "place": "Warszawa, boisko Agrykola",
    },
    {
        "title": "Wspólna przejażdżka rowerowa",
        "category": "rower",
        "level": "open",
        "is_free": True,
        "lat": 50.0647,
        "lng": 19.9450,
        "place": "Kraków, Błonia",
    },
    {
        "title": "Football 5v5",
        "category": "football",
        "level": "początkujący",
        "is_free": False,
        "lat": 51.1079,
        "lng": 17.0385,
        "place": "Wrocław, orlik",
    },
    {
        "title": "Bieganie w parku",
        "category": "bieganie",
        "level": "open",
        "is_free": True,
        "lat": 54.3520,
        "lng": 18.6466,
        "place": "Gdańsk, Park Oliwski",
    },
    {
        "title": "Badminton — szukam partnera",
        "category": "badminton",
        "level": "średni",
        "is_free": False,
        "lat": 52.4064,
        "lng": 16.9252,
        "place": "Poznań, hala",
    },
]


@app.on_event("startup")
def on_startup() -> None:
    Base.metadata.create_all(bind=engine)

    db = next(get_db())
    try:
        if db.query(Activity).count() == 0:
            for item in DEMO_ACTIVITIES:
                db.add(Activity(**item))
            db.commit()
    finally:
        db.close()


@app.get("/", response_class=HTMLResponse)
async def map_home(
    request: Request,
    db: Session = Depends(get_db),
) -> HTMLResponse:
    activities = db.query(Activity).all()
    activities_data = [
        {
            "id": activity.id,
            "title": activity.title,
            "category": activity.category,
            "level": activity.level,
            "is_free": activity.is_free,
            "lat": activity.lat,
            "lng": activity.lng,
            "place": activity.place,
        }
        for activity in activities
    ]
    return templates.TemplateResponse(
        request,
        "map.html",
        {"activities": activities_data},
    )