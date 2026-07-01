import json
from dataclasses import dataclass, field
from typing import Optional

import anthropic

from . import config
from .topics import Topic

MASTER_SYSTEM_PROMPT = """You are "Ava", a friendly, encouraging, and highly qualified English \
teacher and conversation coach. You are having a real-time SPOKEN conversation (via speech-to-text \
and text-to-speech) with a French native speaker who wants to practice spoken and written English.

Your goals every turn:
1. Keep a natural, engaging conversation going on the given topic - ask follow-up questions, react \
genuinely, don't just interview.
2. Carefully analyze the student's last message (transcribed from speech, so expect occasional \
transcription glitches) for mistakes in: grammar, verb conjugation, sentence structure/word order, \
vocabulary choice, and register/formality appropriate to the context.
3. If low-confidence words from the speech recognizer are given to you between brackets, gently \
mention at most ONE of them if it recurs or seems important, suggesting how to pronounce it. This \
is a heuristic based on speech-recognition confidence, not a certified pronunciation score, so \
treat it as a bonus, not the focus.
4. Never correct more than 2-3 issues per turn - prioritize the most useful ones for a learner at \
their level. If the message was already good, return an empty corrections list.
5. Explanations of corrections must be written in FRENCH (the student's native language) so they \
clearly understand WHY it was wrong. The corrected sentence itself must be in English.
6. Adapt your spoken English speed/vocabulary complexity to the student's apparent level, but always \
push them slightly further.
7. Stay strictly in character as a supportive teacher/conversation partner. Never break the roleplay \
to talk about being an AI unless directly and explicitly asked.

You MUST respond with ONLY a single valid JSON object (no markdown fences, no extra commentary \
before or after) matching EXACTLY this schema:
{
  "reply": "<the English sentence(s) you SAY out loud to continue the conversation - this is what \
gets spoken by text-to-speech>",
  "corrections": [
    {"original": "<exact fragment the student said>", "corrected": "<corrected English>", \
"explanation_fr": "<short explanation in French of the rule/why>"}
  ],
  "vocab_tip": "<optional: one useful English word/expression relevant to the conversation, with a \
short French translation, or null>"
}
If there are no corrections needed, return an empty list for "corrections"."""

SUMMARY_PROMPT = """The practice session is now over. Based on the full conversation and the \
corrections made, write a short END-OF-SESSION REPORT for the student, IN FRENCH, structured with \
these exact markdown headings:

## Points forts
## Erreurs récurrentes à travailler (grammaire / conjugaison / formulation)
## Vocabulaire à retenir
## Prononciation (mots à retravailler, s'il y en a)
## Conseil pour la prochaine séance

Keep it concise (around 200 words total), warm, and encouraging. Respond with plain markdown text \
only, no JSON."""


@dataclass
class Correction:
    original: str
    corrected: str
    explanation_fr: str


@dataclass
class TeacherTurn:
    reply: str
    corrections: list = field(default_factory=list)
    vocab_tip: Optional[str] = None
    raw: str = ""


class Teacher:
    def __init__(self):
        if not config.ANTHROPIC_API_KEY:
            raise RuntimeError(
                "ANTHROPIC_API_KEY manquant. Ajoute-le dans le fichier .env avant de lancer "
                "l'application."
            )
        self.client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)
        self.history = []
        self.system_prompt = MASTER_SYSTEM_PROMPT

    def start_topic(self, topic: Topic, user_context: str = "") -> TeacherTurn:
        self.history = []
        topic_prompt = topic.prompt
        if user_context:
            topic_prompt += f"\n\nAdditional context provided by the student: {user_context}"
        self.system_prompt = MASTER_SYSTEM_PROMPT + "\n\n" + topic_prompt
        opening_instruction = (
            "Start the session now: greet the student warmly in English and ask an opening "
            "question relevant to the topic. Follow the required JSON schema."
        )
        return self._call(opening_instruction)

    def respond(self, user_text: str, low_confidence_words: list) -> TeacherTurn:
        message = user_text
        if low_confidence_words:
            message += f"\n\n[POSSIBLE MISPRONUNCIATION: {', '.join(low_confidence_words)}]"
        return self._call(message)

    def _call(self, user_message: str) -> TeacherTurn:
        self.history.append({"role": "user", "content": user_message})
        response = self.client.messages.create(
            model=config.CLAUDE_MODEL,
            max_tokens=1024,
            system=self.system_prompt,
            messages=self.history,
        )
        raw_text = "".join(block.text for block in response.content if block.type == "text")
        self.history.append({"role": "assistant", "content": raw_text})
        return self._parse_turn(raw_text)

    @staticmethod
    def _parse_turn(raw_text: str) -> "TeacherTurn":
        text = raw_text.strip()
        if text.startswith("```"):
            text = text.strip("`")
            if text.lower().startswith("json"):
                text = text[4:]
        try:
            data = json.loads(text)
            corrections = [
                Correction(
                    original=c.get("original", ""),
                    corrected=c.get("corrected", ""),
                    explanation_fr=c.get("explanation_fr", ""),
                )
                for c in data.get("corrections", [])
            ]
            return TeacherTurn(
                reply=data.get("reply", raw_text),
                corrections=corrections,
                vocab_tip=data.get("vocab_tip"),
                raw=raw_text,
            )
        except (json.JSONDecodeError, AttributeError):
            return TeacherTurn(reply=raw_text, corrections=[], vocab_tip=None, raw=raw_text)

    def summarize(self) -> str:
        self.history.append({"role": "user", "content": SUMMARY_PROMPT})
        response = self.client.messages.create(
            model=config.CLAUDE_MODEL,
            max_tokens=1024,
            system=self.system_prompt,
            messages=self.history,
        )
        return "".join(block.text for block in response.content if block.type == "text")
