import tempfile
import unittest
from pathlib import Path

from app.session import SessionRecorder, Turn


class SessionRecorderTests(unittest.TestCase):
    def test_save_creates_files_and_collects_corrections(self):
        with tempfile.TemporaryDirectory() as tmp:
            session = SessionRecorder("general", 30, tmp)
            session.add_turn(Turn(role="user", text="I goed to school"))
            session.add_turn(
                Turn(
                    role="assistant",
                    text="Nice!",
                    corrections=[
                        {
                            "original": "I goed",
                            "corrected": "I went",
                            "explanation_fr": "irrégulier",
                        }
                    ],
                )
            )
            json_path, md_path = session.save(summary_text="Bon travail !")

            self.assertTrue(Path(json_path).exists())
            self.assertTrue(Path(md_path).exists())
            self.assertEqual(len(session.all_corrections()), 1)

    def test_remaining_seconds_never_negative(self):
        with tempfile.TemporaryDirectory() as tmp:
            session = SessionRecorder("general", 0, tmp)
            self.assertEqual(session.remaining_seconds(), 0)
            self.assertTrue(session.is_finished())


if __name__ == "__main__":
    unittest.main()
