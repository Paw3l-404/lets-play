from pathlib import Path
import os
import re

from fastapi import Depends, FastAPI, Form, Request, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from starlette.middleware.sessions import SessionMiddleware
from dotenv import load_dotenv


from auth import hash_password, validate_password, verify_password, pwd_context
from database import Base, engine, get_db
from models import Activity, User
from security import (add_attempt, check_csrf, client_ip, csrf_token,
                      log_event, too_many)

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(title="Let's Play")
load_dotenv(BASE_DIR / ".env")
app.add_middleware(
    SessionMiddleware,
    secret_key=os.environ["SECRET_KEY"],   # bez klucza aplikacja nie wystartuje
    https_only=os.getenv("COOKIE_SECURE") == "1",
    same_site="lax",
    max_age=7 * 24 * 3600,
)
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "templates")
templates.env.globals["csrf_token"] = csrf_token
CATEGORIES = {"siatkówka", "football", "rower", "bieganie", "badminton"}
LEVELS = {"początkujący", "średni", "zaawansowany", "open"}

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


def get_current_user(request: Request, db: Session) -> User | None:
    user_id = request.session.get("user_id")
    if not user_id:
        return None
    user = db.get(User, user_id)
    if not user or not user.is_active or user.session_version != request.session.get("ver"):
        return None
    return user

def start_session(request: Request, user: User) -> None:
    request.session.clear()
    request.session["user_id"] = user.id
    request.session["ver"] = user.session_version


@app.on_event("startup")
def on_startup() -> None:
    Base.metadata.create_all(bind=engine)

    db = next(get_db())
    try:
        if db.query(Activity).count() == 0 and os.getenv("SEED_DEMO") == "1":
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
    user = get_current_user(request, db)
    return templates.TemplateResponse(
        request,
        "map.html",
        {
            "activities": activities_data,
            "user": user,
        },
    )


@app.get("/register", response_class=HTMLResponse)
async def register_page(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(
        request,
        "register.html",
        {"errors": []},
    )

def form_error(request: Request, template: str, errors: list[str], status: int = 400):
    return templates.TemplateResponse(request, template, {"errors": errors}, status_code=status)


@app.post("/register", dependencies=[Depends(check_csrf)])
def register(
    request: Request,
    username: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    password_confirm: str = Form(...),
    db: Session = Depends(get_db),
):
    key = f"register:{client_ip(request)}"
    if too_many(key, limit=10, window=3600):
        return form_error(request, "register.html", ["Zbyt wiele prób. Spróbuj później."], 429)
    add_attempt(key)

    username = username.strip()
    email = email.strip().lower()
    errors = validate_password(password)

    if not re.fullmatch(r"[\w.-]{3,30}", username):
        errors.append("Nazwa: 3-30 znaków (litery, cyfry, _ . -).")
    if len(email) > 255 or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        errors.append("Niepoprawny email.")
    if password != password_confirm:
        errors.append("Hasła nie są takie same.")
    if db.query(User).filter(User.email == email).first():
        errors.append("Ten email jest już zajęty.")
    if db.query(User).filter(User.username == username).first():
        errors.append("Ta nazwa użytkownika jest już zajęta.")
    if errors:
        return form_error(request, "register.html", errors)

    user = User(username=username, email=email, password_hash=hash_password(password))
    db.add(user)
    db.commit()
    log_event(db, request, "register", user.id)
    start_session(request, user)
    return RedirectResponse("/", status_code=303)


@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(
        request,
        "login.html",
        {"errors": []},
    )


@app.post("/login", dependencies=[Depends(check_csrf)])
def login(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db),
):
    email = email.strip().lower()
    ip = client_ip(request)
    pair_key, ip_key = f"login:{ip}:{email}", f"login:{ip}"
    if too_many(pair_key, 5, 900) or too_many(ip_key, 20, 900):
        return form_error(request, "login.html", ["Zbyt wiele prób. Spróbuj za 15 minut."], 429)

    user = db.query(User).filter(User.email == email).first()
    if user:
        ok = verify_password(password, user.password_hash)
    else:
        ok = pwd_context.dummy_verify()  # podobny czas odpowiedzi, zwraca False

    if not ok or not user.is_active:
        add_attempt(pair_key)
        add_attempt(ip_key)
        log_event(db, request, "login_failed", user.id if user else None)
        return form_error(request, "login.html", ["Nieprawidłowy email lub hasło."])

    log_event(db, request, "login", user.id)
    start_session(request, user)
    return RedirectResponse("/", status_code=303)

@app.post("/logout", dependencies=[Depends(check_csrf)])
def logout(request: Request, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if user:
        user.session_version += 1  # wylogowuje ze wszystkich urządzeń
        log_event(db, request, "logout", user.id)
    request.session.clear()
    return RedirectResponse("/", status_code=303)

@app.post("/activities", dependencies=[Depends(check_csrf)])
async def create_activity(
    request: Request,
    title: str = Form(...),
    category: str = Form(...),
    level: str = Form(...),
    place: str = Form(...),
    lat: float = Form(...),
    lng: float = Form(...),
    is_free: str | None = Form(None),
    db: Session = Depends(get_db),
):
    user = get_current_user(request, db)
    if not user:
        title, place = title.strip(), place.strip()[:200]
    if (not 3 <= len(title) <= 200 or not place
            or category not in CATEGORIES or level not in LEVELS
            or not (49 <= lat <= 55 and 14 <= lng <= 24.2)):
        raise HTTPException(400, "Niepoprawne dane aktywności.")

    activity = Activity(
        title=title.strip(),
        category=category.strip(),
        level=level.strip(),
        place=place.strip(),
        lat=lat,
        lng=lng,
        is_free=is_free == "on",
        organizer_id=user.id,
    )
    db.add(activity)
    db.commit()
    return RedirectResponse(url="/", status_code=303)