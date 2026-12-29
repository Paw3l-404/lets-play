from datetime import datetime

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import RedirectResponse

from database import get_db
from models import Activity, Participation, User, now_pl
from security import check_csrf, log_event, require_user

router = APIRouter(prefix="/activities", dependencies=[Depends(check_csrf)])
CATEGORIES = {"siatkówka", "football", "rower", "bieganie", "badminton"}
LEVELS = {"początkujący", "średni", "zaawansowany", "open"}


def get_upcoming(db, activity_id: int) -> Activity:
    a = db.query(Activity).filter(Activity.id == activity_id).with_for_update().first()
    if not a or a.is_cancelled or not a.starts_at or a.starts_at <= now_pl():
        raise HTTPException(404, "Wydarzenie jest niedostępne.")
    return a


def done(db, request, action, user):
    db.commit()
    log_event(db, request, action, user.id)
    return RedirectResponse("/", status_code=303)


@router.post("")
def create(request: Request, title: str = Form(...), category: str = Form(...),
           level: str = Form(...), place: str = Form(...), lat: float = Form(...),
           lng: float = Form(...), starts_at: datetime = Form(...),
           max_participants: int = Form(...), is_free: str | None = Form(None),
           user: User = Depends(require_user), db=Depends(get_db)):
    title, place = title.strip(), place.strip()[:200]
    starts_at = starts_at.replace(tzinfo=None)
    if (not 3 <= len(title) <= 200 or not place or category not in CATEGORIES
            or level not in LEVELS or not (49 <= lat <= 55 and 14 <= lng <= 24.2)
            or starts_at <= now_pl() or not 1 <= max_participants <= 100):
        raise HTTPException(400, "Niepoprawne dane aktywności.")
    db.add(Activity(title=title, category=category, level=level, place=place,
                    lat=lat, lng=lng, is_free=is_free == "on", starts_at=starts_at,
                    max_participants=max_participants, organizer_id=user.id))
    return done(db, request, "activity_create", user)


@router.post("/{activity_id}/join")
def join(activity_id: int, request: Request,
         user: User = Depends(require_user), db=Depends(get_db)):
    a = get_upcoming(db, activity_id)
    if a.organizer_id == user.id or any(p.user_id == user.id for p in a.participations):
        return RedirectResponse("/", status_code=303)
    db.add(Participation(activity_id=a.id, user_id=user.id))
    db.flush()  # najpierw zapis, potem liczenie, żeby nie przekroczyć limitu
    if db.query(Participation).filter_by(activity_id=a.id).count() > a.max_participants:
        db.rollback()
        raise HTTPException(409, "Brak wolnych miejsc.")
    return done(db, request, "activity_join", user)


@router.post("/{activity_id}/leave")
def leave(activity_id: int, request: Request,
          user: User = Depends(require_user), db=Depends(get_db)):
    get_upcoming(db, activity_id)
    db.query(Participation).filter_by(activity_id=activity_id, user_id=user.id).delete()
    return done(db, request, "activity_leave", user)


@router.post("/{activity_id}/cancel")
def cancel(activity_id: int, request: Request,
           user: User = Depends(require_user), db=Depends(get_db)):
    a = get_upcoming(db, activity_id)
    if a.organizer_id != user.id and user.role != "admin":
        raise HTTPException(403, "Brak uprawnień.")
    a.is_cancelled = True
    return done(db, request, "activity_cancel", user)