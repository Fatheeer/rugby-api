import unittest

from app.tts import english_score, pick_default_voice_id


class VoiceSelectionTests(unittest.TestCase):
    def test_scores_explicit_english_locale_highest(self):
        voice = {"id": "TTS_MS_EN-US_ZIRA_11.0", "name": "Microsoft Zira Desktop", "languages": []}
        other = {"id": "TTS_MS_FR-FR_HORTENSE_11.0", "name": "Microsoft Hortense Desktop", "languages": []}
        self.assertGreater(english_score(voice), english_score(other))

    def test_known_english_name_scores_above_unknown_voice(self):
        voice = {"id": "com.apple.speech.synthesis.voice.samantha", "name": "Samantha", "languages": []}
        unknown = {"id": "some-voice-42", "name": "Unknown Voice", "languages": []}
        self.assertGreater(english_score(voice), english_score(unknown))

    def test_french_voice_is_not_mistaken_for_english(self):
        hortense = {"id": "TTS_MS_FR-FR_HORTENSE_11.0", "name": "Microsoft Hortense Desktop", "languages": []}
        self.assertEqual(english_score(hortense), 0)

    def test_pick_default_voice_prefers_english(self):
        voices = [
            {"id": "fr-voice", "name": "Microsoft Hortense Desktop", "languages": []},
            {"id": "en-voice", "name": "Microsoft Zira Desktop", "languages": ["en-US"]},
        ]
        self.assertEqual(pick_default_voice_id(voices), "en-voice")

    def test_pick_default_voice_falls_back_to_first_when_none_match(self):
        voices = [
            {"id": "fr-voice", "name": "Microsoft Hortense Desktop", "languages": []},
            {"id": "de-voice", "name": "Microsoft Hedda Desktop", "languages": []},
        ]
        self.assertEqual(pick_default_voice_id(voices), "fr-voice")

    def test_pick_default_voice_handles_no_voices(self):
        self.assertIsNone(pick_default_voice_id([]))


if __name__ == "__main__":
    unittest.main()
