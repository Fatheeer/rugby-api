import threading

import pyttsx3


class TextToSpeech:
    def __init__(self, rate: int = 175):
        self.rate = rate

    def speak(self, text: str, on_word=None, on_done=None):
        def run():
            engine = pyttsx3.init()
            engine.setProperty("rate", self.rate)
            if on_word:
                engine.connect("started-word", lambda name, location, length: on_word())
            engine.say(text)
            engine.runAndWait()
            engine.stop()
            if on_done:
                on_done()

        threading.Thread(target=run, daemon=True).start()
