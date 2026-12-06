"""Tests for local conversation persistence and failure isolation."""
import tempfile
import unittest
from pathlib import Path

from conversation_store import all_sessions, new_session, save


class ConversationStoreTests(unittest.TestCase):
    def test_session_roundtrip_preserves_draft_and_messages(self):
        with tempfile.TemporaryDirectory() as temp:
            session = new_session()
            session["draft"] = "Draft to keep"
            session["events"].append({"role": "user", "text": "Hello"})
            save(session, temp)
            sessions, errors = all_sessions(temp)
            self.assertFalse(errors)
            self.assertEqual(sessions[0]["draft"], "Draft to keep")
            self.assertEqual(sessions[0]["events"][0]["text"], "Hello")

    def test_bad_history_is_reported_and_left_in_place(self):
        with tempfile.TemporaryDirectory() as temp:
            broken = Path(temp) / "broken.json"
            broken.write_text("{", encoding="utf-8")
            sessions, errors = all_sessions(temp)
            self.assertEqual(sessions, [])
            self.assertEqual(len(errors), 1)
            self.assertTrue(broken.exists())

    def test_invalid_identifier_cannot_escape_history_directory(self):
        with tempfile.TemporaryDirectory() as temp:
            session = new_session()
            session["id"] = "../outside"
            with self.assertRaises(ValueError):
                save(session, temp)


if __name__ == "__main__":
    unittest.main()
