import json
import tempfile
import unittest
from pathlib import Path

from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials

from src import app as app_module
from src.auth import hash_password, load_teachers, verify_password


class PasswordTests(unittest.TestCase):
    def test_hash_verifies_only_the_original_password(self):
        stored_hash = hash_password("teacher-password")

        self.assertTrue(verify_password("teacher-password", stored_hash))
        self.assertFalse(verify_password("different-password", stored_hash))

    def test_malformed_hash_does_not_authenticate(self):
        self.assertFalse(verify_password("password", "not-a-password-hash"))


class TeacherFileTests(unittest.TestCase):
    def test_loads_hashed_teacher_credentials(self):
        stored_hash = hash_password("teacher-password")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "teachers.json"
            path.write_text(
                json.dumps(
                    {
                        "teachers": [
                            {"username": "teacher", "password_hash": stored_hash}
                        ]
                    }
                ),
                encoding="utf-8",
            )

            self.assertEqual(load_teachers(path), {"teacher": stored_hash})

    def test_rejects_malformed_teacher_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "teachers.json"
            path.write_text('{"teachers": "not-a-list"}', encoding="utf-8")

            with self.assertRaises(ValueError):
                load_teachers(path)


class TeacherAuthorizationTests(unittest.TestCase):
    def test_requires_a_valid_unexpired_bearer_token(self):
        with self.assertRaises(HTTPException) as error:
            app_module.require_teacher(None)
        self.assertEqual(error.exception.status_code, 401)

        app_module.active_tokens["valid-token"] = ("teacher", 10**20)
        credentials = HTTPAuthorizationCredentials(
            scheme="Bearer", credentials="valid-token"
        )
        self.assertEqual(app_module.require_teacher(credentials), "teacher")
        del app_module.active_tokens["valid-token"]

    def test_rejects_expired_bearer_token(self):
        app_module.active_tokens["expired-token"] = ("teacher", 0)
        credentials = HTTPAuthorizationCredentials(
            scheme="Bearer", credentials="expired-token"
        )
        with self.assertRaises(HTTPException) as error:
            app_module.require_teacher(credentials)

        self.assertEqual(error.exception.status_code, 401)
        self.assertNotIn("expired-token", app_module.active_tokens)


if __name__ == "__main__":
    unittest.main()
