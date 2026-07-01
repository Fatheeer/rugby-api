import json
import time
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path


@dataclass
class Turn:
    role: str
    text: str
    corrections: list = field(default_factory=list)
    vocab_tip: str = None
    low_confidence_words: list = field(default_factory=list)
    timestamp: float = field(default_factory=time.time)


class SessionRecorder:
    def __init__(self, topic_id: str, duration_minutes: int, sessions_dir):
        self.topic_id = topic_id
        self.duration_minutes = duration_minutes
        self.start_time = time.time()
        self.turns = []
        self.sessions_dir = Path(sessions_dir)
        self.sessions_dir.mkdir(parents=True, exist_ok=True)
        self.id = datetime.now().strftime("%Y%m%d_%H%M%S")

    def add_turn(self, turn: Turn):
        self.turns.append(turn)

    def elapsed_seconds(self) -> float:
        return time.time() - self.start_time

    def remaining_seconds(self) -> float:
        return max(0.0, self.duration_minutes * 60 - self.elapsed_seconds())

    def is_finished(self) -> bool:
        return self.remaining_seconds() <= 0

    def all_corrections(self):
        corrections = []
        for turn in self.turns:
            corrections.extend(turn.corrections)
        return corrections

    def save(self, summary_text: str = ""):
        data = {
            "id": self.id,
            "topic": self.topic_id,
            "duration_minutes": self.duration_minutes,
            "turns": [
                {
                    "role": t.role,
                    "text": t.text,
                    "corrections": t.corrections,
                    "vocab_tip": t.vocab_tip,
                    "low_confidence_words": t.low_confidence_words,
                    "timestamp": t.timestamp,
                }
                for t in self.turns
            ],
            "summary": summary_text,
        }
        json_path = self.sessions_dir / f"session_{self.id}.json"
        json_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

        md_path = self.sessions_dir / f"session_{self.id}.md"
        md_lines = [f"# Séance du {self.id}", f"Sujet : {self.topic_id}", "", summary_text]
        md_path.write_text("\n".join(md_lines), encoding="utf-8")

        return json_path, md_path
