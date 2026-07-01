import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
SESSIONS_DIR = Path(os.getenv("SESSIONS_DIR", BASE_DIR / "sessions"))
VOSK_MODEL_DIR = Path(os.getenv("VOSK_MODEL_PATH", BASE_DIR / "vosk-model"))

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "claude-opus-4-8")

SAMPLE_RATE = 16000
LOW_CONFIDENCE_THRESHOLD = float(os.getenv("LOW_CONFIDENCE_THRESHOLD", "0.6"))
TTS_RATE = int(os.getenv("TTS_RATE", "175"))
TTS_VOICE_ID = os.getenv("TTS_VOICE_ID") or None

SESSIONS_DIR.mkdir(parents=True, exist_ok=True)
