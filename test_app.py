import os
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from secure_flask import app


class FlaskChecks(unittest.TestCase):
    def test_search_and_response_policy(self):
        with tempfile.TemporaryDirectory() as folder:
            db = Path(folder, 'sample.sqlite3')
            with sqlite3.connect(db) as conn:
                conn.execute('CREATE TABLE posts(id INTEGER, title TEXT, body TEXT)')
                conn.execute('INSERT INTO posts VALUES (?, ?, ?)', (1, "O'Reilly", 'sample'))
            with patch.dict(os.environ, DB_PATH=str(db)), app.test_client() as client:
                response = client.get('/search', query_string={'q': "O'Reilly"})
                self.assertEqual(response.status_code, 200)
                self.assertIn(b'O&#39;Reilly', response.data)
                self.assertIn('Content-Security-Policy', response.headers)
                self.assertEqual(client.get('/profile').status_code, 302)
