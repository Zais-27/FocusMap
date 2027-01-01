import os
import sqlite3
import tempfile
import unittest

from app import app, validate_session


class FocusMapTests(unittest.TestCase):

    def setUp(self):
        # Create a temporary database
        self.temp_dir = tempfile.TemporaryDirectory()

        self.db_path = os.path.join(
            self.temp_dir.name,
            "test_focusmap.db"
        )

        app.config["TESTING"] = True
        app.config["DATABASE"] = self.db_path

        self.client = app.test_client()

        # Create database table
        connection = sqlite3.connect(self.db_path)

        connection.execute("""
            CREATE TABLE study_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                subject TEXT NOT NULL,
                duration INTEGER NOT NULL,
                focus INTEGER NOT NULL,
                difficulty INTEGER NOT NULL,
                sleep REAL NOT NULL,
                method TEXT NOT NULL,
                session_time TEXT NOT NULL
            )
        """)

        connection.commit()
        connection.close()

    def tearDown(self):
        self.temp_dir.cleanup()

    def valid_data(self):
        return {
            "subject": "Mathematics",
            "duration": "60",
            "focus": "8",
            "difficulty": "7",
            "sleep": "8",
            "method": "Practice Problems",
            "session_time": "16:30"
        }

    def test_home_page(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)

    def test_add_valid_session(self):
        response = self.client.post(
            "/add-session",
            data=self.valid_data()
        )

        self.assertEqual(response.status_code, 302)

        connection = sqlite3.connect(self.db_path)

        count = connection.execute(
            "SELECT COUNT(*) FROM study_sessions"
        ).fetchone()[0]

        connection.close()

        self.assertEqual(count, 1)

    def test_invalid_focus(self):
        data = self.valid_data()
        data["focus"] = "15"

        response = self.client.post(
            "/add-session",
            data=data
        )

        self.assertEqual(response.status_code, 400)

        connection = sqlite3.connect(self.db_path)

        count = connection.execute(
            "SELECT COUNT(*) FROM study_sessions"
        ).fetchone()[0]

        connection.close()

        self.assertEqual(count, 0)

    def test_invalid_sleep(self):
        data = self.valid_data()
        data["sleep"] = "nan"

        errors = validate_session(data)

        self.assertIn(
            "Sleep must be a finite number.",
            errors
        )

    def test_edit_missing_session(self):
        response = self.client.get("/edit-session/999")

        self.assertEqual(response.status_code, 404)

    def test_delete_missing_session(self):
        response = self.client.post("/delete-session/999")

        self.assertEqual(response.status_code, 404)

    def test_empty_dashboard(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)

        self.assertIn(
            b"0",
            response.data
        )
    def test_add_session_flash_message(self):

        response = self.client.post(
            "/add-session",
            data=self.valid_data(),
            follow_redirects=True
        )

        self.assertEqual(response.status_code, 200)

        self.assertIn(
            b"Study session added successfully!",
            response.data
        )


    def test_delete_session_flash_message(self):

        # Create a session first
        self.client.post(
            "/add-session",
            data=self.valid_data()
        )

        # Delete the session
        response = self.client.post(
            "/delete-session/1",
            follow_redirects=True
        )

        self.assertEqual(response.status_code, 200)

        self.assertIn(
            b"Study session deleted successfully!",
            response.data
        )
            

if __name__ == "__main__":
    unittest.main()