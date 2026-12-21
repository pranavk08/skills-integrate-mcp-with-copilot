import base64
import hashlib
import hmac
import json
import secrets
from pathlib import Path

PASSWORD_ITERATIONS = 600_000


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    password_hash = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, PASSWORD_ITERATIONS
    )
    salt_text = base64.urlsafe_b64encode(salt).decode("ascii")
    hash_text = base64.urlsafe_b64encode(password_hash).decode("ascii")
    return f"pbkdf2_sha256${PASSWORD_ITERATIONS}${salt_text}${hash_text}"


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        algorithm, iterations_text, salt_text, expected_hash = stored_hash.split("$")
        if algorithm != "pbkdf2_sha256":
            return False
        iterations = int(iterations_text)
        if iterations < 1:
            return False
        salt = base64.urlsafe_b64decode(salt_text.encode("ascii"))
        actual_hash = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), salt, iterations
        )
        actual_hash_text = base64.urlsafe_b64encode(actual_hash).decode("ascii")
        return hmac.compare_digest(actual_hash_text, expected_hash)
    except (ValueError, TypeError):
        return False


def load_teachers(path: Path) -> dict[str, str]:
    with path.open(encoding="utf-8") as file:
        data = json.load(file)

    teachers = data.get("teachers") if isinstance(data, dict) else None
    if not isinstance(teachers, list):
        raise ValueError(f"{path} must contain a 'teachers' list")

    credentials = {}
    for teacher in teachers:
        if (
            not isinstance(teacher, dict)
            or not isinstance(teacher.get("username"), str)
            or not isinstance(teacher.get("password_hash"), str)
        ):
            raise ValueError(
                f"Each teacher in {path} must have a username and password_hash"
            )
        credentials[teacher["username"]] = teacher["password_hash"]
    return credentials
