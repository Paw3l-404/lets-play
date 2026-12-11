from pathlib import Path

from fastapi import Depends, FastAPI, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from starlette.middleware.sessions import SessionMiddleware

from auth import hash_password, validate_password, verify_password
from database import Base, engine, get_db
from models import Activity, User

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(title="Let's Play")
app.add_middleware(SessionMiddleware, secret_key="dev-secret-change-me")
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


def get_current_user(request: Request, db: Session) -> User | None:
    user_id = request.session.get("user_id")
    if not user_id:
        return None
    return db.query(User).filter(User.id == user_id).first()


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


@app.post("/register", response_class=HTMLResponse)
async def register(
    request: Request,
    username: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    password_confirm: str = Form(...),
    db: Session = Depends(get_db),
):
    errors: list[str] = []
    username = username.strip()
    email = email.strip().lower()

    if len(username) < 3:
        errors.append("Nazwa użytkownika musi mieć minimum 3 znaki.")
    if password != password_confirm:
        errors.append("Hasła nie są takie same.")
    errors.extend(validate_password(password))

    if db.query(User).filter(User.email == email).first():
        errors.append("Ten email jest już zajęty.")
    if db.query(User).filter(User.username == username).first():
        errors.append("Ta nazwa użytkownika jest już zajęta.")

    if errors:
        return templates.TemplateResponse(
            request,
            "register.html",
            {"errors": errors},
            status_code=400,
        )

    user = User(
        username=username,
        email=email,
        password_hash=hash_password(password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    request.session["user_id"] = user.id
    return RedirectResponse(url="/", status_code=303)


@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(
        request,
        "login.html",
        {"errors": []},
    )


@app.post("/login", response_class=HTMLResponse)
async def login(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db),
):
    email = email.strip().lower()
    user = db.query(User).filter(User.email == email).first()

    if not user or not verify_password(password, user.password_hash):
        return templates.TemplateResponse(
            request,
            "login.html",
            {"errors": ["Nieprawidłowy email lub hasło."]},
            status_code=400,
        )

    request.session["user_id"] = user.id
    return RedirectResponse(url="/", status_code=303)


@app.post("/logout")
async def logout(request: Request):
    request.session.clear()
    return RedirectResponse(url="/", status_code=303)


@app.post("/activities")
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
        return RedirectResponse(url="/login", status_code=303)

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