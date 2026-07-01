import threading

import pyttsx3

_KNOWN_ENGLISH_VOICE_NAMES = (
    "zira", "david", "mark", "hazel", "susan", "george", "aria", "guy",
    "jenny", "sonia", "libby", "ryan", "samantha", "alex", "victoria",
    "daniel", "karen", "moira", "tessa", "catherine",
)


def list_voices():
    """Return the TTS voices installed on this system as a list of dicts."""
    try:
        engine = pyttsx3.init()
    except Exception:  # noqa: BLE001
        return []
    voices = []
    for voice in engine.getProperty("voices"):
        voices.append(
            {
                "id": voice.id,
                "name": voice.name,
                "languages": getattr(voice, "languages", []) or [],
            }
        )
    engine.stop()
    return voices


def english_score(voice_info: dict) -> int:
    """Heuristic score of how likely a voice is to speak English well.

    Voice metadata is inconsistent across OSes (SAPI5 on Windows, NSSpeech on
    macOS, espeak on Linux), so this combines a few weak signals instead of
    relying on a single reliable field.
    """
    haystack = " ".join(
        [voice_info.get("name") or "", voice_info.get("id") or ""]
        + [str(lang) for lang in (voice_info.get("languages") or [])]
    ).lower()

    if "en-us" in haystack or "en_us" in haystack:
        return 3
    if "en-gb" in haystack or "en_gb" in haystack or "en-au" in haystack:
        return 3
    if "english" in haystack:
        return 2
    if any(name in haystack for name in _KNOWN_ENGLISH_VOICE_NAMES):
        return 2
    tokens = haystack.replace("_", "-").split()
    if any(token == "en" or token.startswith("en-") for token in tokens):
        return 1
    return 0


def pick_default_voice_id(voices=None):
    voices = list_voices() if voices is None else voices
    if not voices:
        return None
    best = max(voices, key=english_score)
    return best["id"] if english_score(best) > 0 else voices[0]["id"]


class TextToSpeech:
    def __init__(self, rate: int = 175, voice_id: str = None):
        self.rate = rate
        self.voice_id = voice_id or pick_default_voice_id()

    def speak(self, text: str, on_word=None, on_done=None):
        def run():
            engine = pyttsx3.init()
            engine.setProperty("rate", self.rate)
            if self.voice_id:
                engine.setProperty("voice", self.voice_id)
            if on_word:
                engine.connect("started-word", lambda name, location, length: on_word())
            engine.say(text)
            engine.runAndWait()
            engine.stop()
            if on_done:
                on_done()

        threading.Thread(target=run, daemon=True).start()
