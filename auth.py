import re

from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

PASSWORD_RULES = [
    "minimum 8 znaków",
    "przynajmniej 1 litera",
    "przynajmniej 1 cyfra",
]


def validate_password(password: str) -> list[str]:
    """Zwraca listę błędów. Pusta lista = hasło OK."""
    errors: list[str] = []

    if len(password) < 8:
        errors.append("Hasło musi mieć minimum 8 znaków.")
    if not re.search(r"[A-Za-zĄąĆćĘęŁłŃńÓóŚśŹźŻż]", password):
        errors.append("Hasło musi zawierać przynajmniej 1 literę.")
    if not re.search(r"\d", password):
        errors.append("Hasło musi zawierać przynajmniej 1 cyfrę.")
    if len(password.encode()) > 72:
        errors.append("Hasło jest za długie (maks. 72 bajty).")
    return errors


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_password: str, password_hash: str) -> bool:
    return pwd_context.verify(plain_password, password_hash)