import json
import wave

from vosk import KaldiRecognizer, Model


class SpeechToText:
    def __init__(self, model_path: str):
        self.model = Model(model_path)

    def transcribe_wav(self, wav_path: str, low_confidence_threshold: float = 0.6):
        wf = wave.open(wav_path, "rb")
        try:
            rec = KaldiRecognizer(self.model, wf.getframerate())
            rec.SetWords(True)

            results = []
            while True:
                data = wf.readframes(4000)
                if len(data) == 0:
                    break
                if rec.AcceptWaveform(data):
                    results.append(json.loads(rec.Result()))
            results.append(json.loads(rec.FinalResult()))
        finally:
            wf.close()

        text_parts = []
        low_confidence_words = []
        for result in results:
            text = result.get("text", "")
            if text:
                text_parts.append(text)
            for word_info in result.get("result", []):
                if word_info.get("conf", 1.0) < low_confidence_threshold:
                    low_confidence_words.append(word_info.get("word", ""))

        return " ".join(text_parts).strip(), low_confidence_words
