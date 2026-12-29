import secrets
import time
from collections import defaultdict

from fastapi import Form, HTTPException, Request

from models import AuditLog

_attempts: dict[str, list[float]] = defaultdict(list)


def csrf_token(request: Request) -> str:
    if "csrf" not in request.session:
        request.session["csrf"] = secrets.token_urlsafe(32)
    return request.session["csrf"]


def check_csrf(request: Request, csrf: str = Form("")) -> None:
    expected = request.session.get("csrf", "")
    if not expected or not secrets.compare_digest(csrf.encode(), expected.encode()):
        raise HTTPException(403, "Sesja formularza wygasła. Odśwież stronę.")


def too_many(key: str, limit: int, window: int) -> bool:
    now = time.monotonic()
    _attempts[key] = [t for t in _attempts[key] if now - t < window]
    return len(_attempts[key]) >= limit


def add_attempt(key: str) -> None:
    _attempts[key].append(time.monotonic())


def client_ip(request: Request) -> str:
    return request.client.host if request.client else "?"


def log_event(db, request: Request, action: str, user_id: int | None = None) -> None:
    db.add(AuditLog(action=action, user_id=user_id, ip=client_ip(request)))
    db.commit()