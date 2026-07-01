import unittest

from app.teacher import Teacher


class ParseTurnTests(unittest.TestCase):
    def test_parses_valid_json(self):
        raw = (
            '{"reply": "Nice! Tell me more.", '
            '"corrections": [{"original": "I goed", "corrected": "I went", '
            '"explanation_fr": "Verbe irrégulier: go -> went"}], '
            '"vocab_tip": "commute = trajet domicile-travail"}'
        )
        turn = Teacher._parse_turn(raw)
        self.assertEqual(turn.reply, "Nice! Tell me more.")
        self.assertEqual(len(turn.corrections), 1)
        self.assertEqual(turn.corrections[0].corrected, "I went")
        self.assertEqual(turn.vocab_tip, "commute = trajet domicile-travail")

    def test_strips_markdown_fences(self):
        raw = '```json\n{"reply": "Hi", "corrections": [], "vocab_tip": null}\n```'
        turn = Teacher._parse_turn(raw)
        self.assertEqual(turn.reply, "Hi")
        self.assertEqual(turn.corrections, [])
        self.assertIsNone(turn.vocab_tip)

    def test_falls_back_on_invalid_json(self):
        raw = "Sorry, I can't format that as JSON right now."
        turn = Teacher._parse_turn(raw)
        self.assertEqual(turn.reply, raw)
        self.assertEqual(turn.corrections, [])


if __name__ == "__main__":
    unittest.main()
