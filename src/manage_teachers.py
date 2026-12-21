import getpass
import json
import sys
from pathlib import Path

from .auth import hash_password, load_teachers

TEACHERS_FILE = Path(__file__).parent / "teachers.json"


def main() -> None:
    if len(sys.argv) != 3 or sys.argv[1] != "add":
        raise SystemExit("Usage: python manage_teachers.py add <username>")

    username = sys.argv[2].strip()
    if not username:
        raise SystemExit("Username cannot be empty")

    teachers = load_teachers(TEACHERS_FILE)
    if username in teachers:
        raise SystemExit(f"Teacher {username!r} already exists")

    password = getpass.getpass("New password: ")
    if not password:
        raise SystemExit("Password cannot be empty")
    if password != getpass.getpass("Confirm password: "):
        raise SystemExit("Passwords do not match")

    records = [
        {"username": name, "password_hash": password_hash}
        for name, password_hash in teachers.items()
    ]
    records.append({"username": username, "password_hash": hash_password(password)})
    TEACHERS_FILE.write_text(
        json.dumps({"teachers": records}, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Added teacher {username!r}")


if __name__ == "__main__":
    main()
