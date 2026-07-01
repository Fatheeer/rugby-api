import os
import threading
import tkinter as tk
from tkinter import messagebox, ttk

from . import config
from .audio_io import Recorder
from .avatar import AvatarWidget
from .session import SessionRecorder, Turn
from .stt import SpeechToText
from .teacher import Teacher
from .topics import TOPICS, get_topic
from .tts import TextToSpeech, list_voices, pick_default_voice_id

DURATIONS = [30, 45, 60]


class CoachApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("English Coach - Ava")
        self.geometry("780x680")
        self.minsize(680, 600)

        self.teacher = None
        self.stt = None
        self.tts = None
        self.recorder = Recorder(samplerate=config.SAMPLE_RATE)
        self.session = None

        self.container = tk.Frame(self)
        self.container.pack(fill="both", expand=True)

        self._show_setup()

    def _clear_container(self):
        for widget in self.container.winfo_children():
            widget.destroy()

    def _show_setup(self):
        self._clear_container()
        SetupFrame(self.container, self).pack(fill="both", expand=True)

    def _ensure_backend(self) -> bool:
        if self.teacher is None:
            try:
                self.teacher = Teacher()
            except RuntimeError as exc:
                messagebox.showerror("Configuration manquante", str(exc))
                return False

        if self.stt is None:
            if not config.VOSK_MODEL_DIR.exists():
                messagebox.showerror(
                    "Modèle vocal manquant",
                    f"Le modèle Vosk est introuvable dans {config.VOSK_MODEL_DIR}.\n\n"
                    "Lance `python setup_vosk_model.py` avant de démarrer une séance.",
                )
                return False
            try:
                self.stt = SpeechToText(str(config.VOSK_MODEL_DIR))
            except Exception as exc:  # noqa: BLE001
                messagebox.showerror("Erreur Vosk", str(exc))
                return False

        return True

    def start_session(self, topic_id: str, duration_minutes: int, user_context: str, voice_id: str = None):
        if not self._ensure_backend():
            return
        self.tts = TextToSpeech(rate=config.TTS_RATE, voice_id=voice_id or config.TTS_VOICE_ID)
        topic = get_topic(topic_id)
        self.session = SessionRecorder(topic_id, duration_minutes, config.SESSIONS_DIR)
        self._clear_container()
        session_frame = SessionFrame(self.container, self, topic, user_context)
        session_frame.pack(fill="both", expand=True)
        session_frame.begin()

    def show_summary(self, summary_text: str):
        self._clear_container()
        SummaryFrame(self.container, self, summary_text).pack(fill="both", expand=True)


class SetupFrame(tk.Frame):
    def __init__(self, master, app: CoachApp):
        super().__init__(master, padx=24, pady=24)
        self.app = app

        tk.Label(self, text="English Coach avec Ava", font=("Helvetica", 20, "bold")).pack(pady=(0, 4))
        tk.Label(
            self,
            text=(
                "Entraîne-toi à l'oral et à l'écrit en anglais avec un avatar qui corrige ta "
                "grammaire, ta conjugaison, ton vocabulaire et signale les mots mal reconnus."
            ),
            wraplength=640,
            justify="left",
        ).pack(pady=(0, 16))

        tk.Label(self, text="1. Choisis un sujet :", font=("Helvetica", 12, "bold")).pack(anchor="w")
        self.topic_var = tk.StringVar(value=TOPICS[0].id)
        topic_frame = tk.Frame(self)
        topic_frame.pack(fill="x", pady=(4, 4))
        for topic in TOPICS:
            tk.Radiobutton(
                topic_frame,
                text=topic.label,
                variable=self.topic_var,
                value=topic.id,
                command=self._on_topic_change,
                anchor="w",
                justify="left",
            ).pack(fill="x")

        self.context_label = tk.Label(self, anchor="w", wraplength=640, justify="left")
        self.context_text = tk.Text(self, height=3, wrap="word")
        self._on_topic_change()

        tk.Label(self, text="2. Durée de la séance :", font=("Helvetica", 12, "bold")).pack(
            anchor="w", pady=(12, 0)
        )
        self.duration_var = tk.IntVar(value=30)
        dur_frame = tk.Frame(self)
        dur_frame.pack(fill="x", pady=(4, 16))
        for duration in DURATIONS:
            tk.Radiobutton(
                dur_frame, text=f"{duration} min", variable=self.duration_var, value=duration
            ).pack(side="left", padx=(0, 16))

        tk.Label(self, text="3. Voix d'Ava :", font=("Helvetica", 12, "bold")).pack(anchor="w")
        voice_frame = tk.Frame(self)
        voice_frame.pack(fill="x", pady=(4, 16))

        self.voices = list_voices()
        default_voice_id = config.TTS_VOICE_ID or pick_default_voice_id(self.voices)
        if self.voices:
            names = [v["name"] for v in self.voices]
            default_name = next(
                (v["name"] for v in self.voices if v["id"] == default_voice_id), names[0]
            )
        else:
            names = ["(voix par défaut du système)"]
            default_name = names[0]

        self.voice_var = tk.StringVar(value=default_name)
        ttk.Combobox(
            voice_frame, textvariable=self.voice_var, values=names, state="readonly", width=42
        ).pack(side="left")
        tk.Button(voice_frame, text="🔊 Tester la voix", command=self._test_voice).pack(
            side="left", padx=(8, 0)
        )
        if not self.voices:
            tk.Label(
                self,
                text=(
                    "Aucune voix détectée sur ce système. Si le son ne fonctionne pas, vérifie "
                    "l'installation de la synthèse vocale (voir README)."
                ),
                fg="#b34700",
                wraplength=640,
            ).pack(anchor="w", pady=(0, 12))

        tk.Button(
            self,
            text="Commencer la séance 🎤",
            font=("Helvetica", 13, "bold"),
            command=self._start,
            bg="#4a7dfc",
            fg="white",
            padx=16,
            pady=8,
        ).pack(pady=8)

        tk.Label(
            self,
            text=(
                "Astuce : cette application fonctionne 100% en local pour la voix (pas de "
                "navigateur, pas de popup micro à répétition)."
            ),
            fg="#666666",
            wraplength=640,
        ).pack(side="bottom", pady=(16, 0))

    def _on_topic_change(self):
        topic = get_topic(self.topic_var.get())
        if topic.needs_context:
            self.context_label.config(text=topic.context_placeholder)
            self.context_label.pack(anchor="w", pady=(4, 2))
            self.context_text.pack(fill="x", pady=(0, 4))
        else:
            self.context_label.pack_forget()
            self.context_text.pack_forget()

    def _selected_voice_id(self):
        name = self.voice_var.get()
        for voice in self.voices:
            if voice["name"] == name:
                return voice["id"]
        return None

    def _test_voice(self):
        voice_id = self._selected_voice_id()
        tester = TextToSpeech(rate=config.TTS_RATE, voice_id=voice_id)
        tester.speak("Hello! This is how I sound. Nice to meet you.")

    def _start(self):
        topic_id = self.topic_var.get()
        duration = self.duration_var.get()
        context = self.context_text.get("1.0", "end").strip()
        voice_id = self._selected_voice_id()
        self.app.start_session(topic_id, duration, context, voice_id)


class SessionFrame(tk.Frame):
    def __init__(self, master, app: CoachApp, topic, user_context: str):
        super().__init__(master, padx=16, pady=16)
        self.app = app
        self.topic = topic
        self.user_context = user_context
        self.recording = False
        self.busy = False
        self.session_ended = False

        top = tk.Frame(self)
        top.pack(fill="x")
        tk.Label(top, text=f"Sujet : {topic.label}", font=("Helvetica", 12, "bold")).pack(side="left")
        self.timer_label = tk.Label(top, text="--:--", font=("Helvetica", 12))
        self.timer_label.pack(side="right")

        middle = tk.Frame(self)
        middle.pack(fill="both", expand=True, pady=(8, 8))

        avatar_frame = tk.Frame(middle)
        avatar_frame.pack(side="left", padx=(0, 12))
        self.avatar = AvatarWidget(avatar_frame, size=200)
        self.avatar.pack()
        self.status_label = tk.Label(avatar_frame, text="Ava se prépare...", fg="#666666", wraplength=200)
        self.status_label.pack(pady=(6, 0))

        chat_frame = tk.Frame(middle)
        chat_frame.pack(side="left", fill="both", expand=True)
        self.chat_text = tk.Text(chat_frame, wrap="word", state="disabled", height=18)
        self.chat_text.pack(fill="both", expand=True)
        self.chat_text.tag_configure("user", foreground="#1a4fb4", font=("Helvetica", 10, "bold"))
        self.chat_text.tag_configure("ava", foreground="#0a7d3c", font=("Helvetica", 10, "bold"))
        self.chat_text.tag_configure("correction", foreground="#b34700")
        self.chat_text.tag_configure("vocab", foreground="#6a1b9a")

        bottom = tk.Frame(self)
        bottom.pack(fill="x", pady=(8, 0))
        self.mic_button = tk.Button(
            bottom,
            text="🎤 Parler",
            font=("Helvetica", 12, "bold"),
            command=self._toggle_recording,
            state="disabled",
            padx=14,
            pady=6,
        )
        self.mic_button.pack(side="left")
        tk.Button(bottom, text="Terminer la séance", command=self._end_session).pack(side="right")

    def begin(self):
        self._append_chat("Ava se connecte...\n", "ava")
        self._run_async(
            lambda: self.app.teacher.start_topic(self.topic, self.user_context),
            self._on_opening_ready,
        )
        self._tick_timer()

    def _run_async(self, work, on_done):
        def runner():
            try:
                result = work()
                error = None
            except Exception as exc:  # noqa: BLE001
                result = None
                error = exc
            self.after(0, lambda: on_done(result, error))

        threading.Thread(target=runner, daemon=True).start()

    def _tick_timer(self):
        if self.session_ended:
            return
        remaining = int(self.app.session.remaining_seconds())
        minutes, seconds = divmod(max(0, remaining), 60)
        self.timer_label.config(text=f"{minutes:02d}:{seconds:02d}")
        if remaining <= 0:
            self.mic_button.config(state="disabled")
            self.status_label.config(text="Temps écoulé ! Clique sur 'Terminer la séance'.")
        else:
            self.after(1000, self._tick_timer)

    def _append_chat(self, text: str, tag: str = None):
        self.chat_text.config(state="normal")
        if tag:
            self.chat_text.insert("end", text, tag)
        else:
            self.chat_text.insert("end", text)
        self.chat_text.see("end")
        self.chat_text.config(state="disabled")

    def _render_turn(self, teacher_turn):
        for correction in teacher_turn.corrections:
            self._append_chat(
                f"  ✏️  \"{correction.original}\" → \"{correction.corrected}\"\n"
                f"     {correction.explanation_fr}\n",
                "correction",
            )
        self._append_chat("Ava : ", "ava")
        self._append_chat(teacher_turn.reply + "\n")
        if teacher_turn.vocab_tip:
            self._append_chat(f"  💡 {teacher_turn.vocab_tip}\n", "vocab")

    def _on_opening_ready(self, teacher_turn, error):
        if error is not None:
            messagebox.showerror("Erreur", f"Impossible de contacter Ava : {error}")
            return
        self.app.session.add_turn(
            Turn(
                role="assistant",
                text=teacher_turn.reply,
                corrections=[c.__dict__ for c in teacher_turn.corrections],
                vocab_tip=teacher_turn.vocab_tip,
            )
        )
        self._render_turn(teacher_turn)
        self._speak(teacher_turn.reply, on_done=self._enable_mic)

    def _toggle_recording(self):
        if self.busy:
            return
        if not self.recording:
            self._start_recording()
        else:
            self._stop_recording()

    def _start_recording(self):
        self.recording = True
        self.mic_button.config(text="⏹ Arrêter", bg="#d9453f", fg="white")
        self.status_label.config(text="🔴 Enregistrement... clique pour arrêter.")
        self.app.recorder.start()

    def _stop_recording(self):
        self.recording = False
        self.busy = True
        self.mic_button.config(text="🎤 Parler", bg="SystemButtonFace", fg="black", state="disabled")
        self.status_label.config(text="Ava écoute et réfléchit...")
        tmp_path = str(config.SESSIONS_DIR / f"_tmp_{self.app.session.id}.wav")
        self.app.recorder.stop_and_save(tmp_path)
        self._run_async(lambda: self._process_recording(tmp_path), self._on_turn_ready)

    def _process_recording(self, wav_path: str):
        text, low_confidence_words = self.app.stt.transcribe_wav(
            wav_path, config.LOW_CONFIDENCE_THRESHOLD
        )
        try:
            os.remove(wav_path)
        except OSError:
            pass

        if not text:
            return {"status": "empty"}

        teacher_turn = self.app.teacher.respond(text, low_confidence_words)
        return {
            "status": "ok",
            "text": text,
            "low_confidence_words": low_confidence_words,
            "turn": teacher_turn,
        }

    def _on_turn_ready(self, result, error):
        self.busy = False
        if error is not None:
            messagebox.showerror("Erreur", f"Une erreur est survenue : {error}")
            self._enable_mic()
            return

        if result["status"] == "empty":
            self.status_label.config(text="Je n'ai rien entendu, réessaie.")
            self._enable_mic()
            return

        text = result["text"]
        low_confidence_words = result["low_confidence_words"]
        teacher_turn = result["turn"]

        self._append_chat(f"Toi : {text}\n", "user")
        self.app.session.add_turn(
            Turn(role="user", text=text, low_confidence_words=low_confidence_words)
        )
        self._render_turn(teacher_turn)
        self.app.session.add_turn(
            Turn(
                role="assistant",
                text=teacher_turn.reply,
                corrections=[c.__dict__ for c in teacher_turn.corrections],
                vocab_tip=teacher_turn.vocab_tip,
            )
        )
        self._speak(teacher_turn.reply, on_done=self._enable_mic)

    def _enable_mic(self):
        if self.session_ended:
            return
        remaining = self.app.session.remaining_seconds() if self.app.session else 0
        if remaining <= 0:
            self.status_label.config(text="Temps écoulé ! Clique sur 'Terminer la séance'.")
            return
        self.mic_button.config(state="normal", text="🎤 Parler")
        self.status_label.config(text="À toi de parler.")

    def _speak(self, text: str, on_done=None):
        def word_cb():
            self.after(0, self.avatar.toggle_mouth)

        def done_cb():
            self.after(0, self.avatar.set_mouth_closed)
            if on_done:
                self.after(0, on_done)

        self.app.tts.speak(text, on_word=word_cb, on_done=done_cb)

    def _end_session(self):
        if self.session_ended:
            return
        self.session_ended = True
        self.mic_button.config(state="disabled")
        self.status_label.config(text="Génération du bilan de la séance...")
        self._run_async(lambda: self.app.teacher.summarize(), self._on_summary_ready)

    def _on_summary_ready(self, summary, error):
        if error is not None:
            summary = f"(Impossible de générer le bilan : {error})"
        self.app.session.save(summary_text=summary or "")
        self.app.show_summary(summary or "")


class SummaryFrame(tk.Frame):
    def __init__(self, master, app: CoachApp, summary_text: str):
        super().__init__(master, padx=24, pady=24)
        self.app = app

        tk.Label(self, text="Bilan de la séance", font=("Helvetica", 18, "bold")).pack(pady=(0, 12))

        text_widget = tk.Text(self, wrap="word")
        text_widget.insert("1.0", summary_text or "(Pas de bilan disponible.)")
        text_widget.config(state="disabled")
        text_widget.pack(fill="both", expand=True, pady=(0, 12))

        btn_frame = tk.Frame(self)
        btn_frame.pack()
        tk.Button(btn_frame, text="Nouvelle séance", command=self._restart).pack(side="left", padx=6)
        tk.Button(btn_frame, text="Quitter", command=self.app.destroy).pack(side="left", padx=6)

    def _restart(self):
        self.app.session = None
        self.app._show_setup()
