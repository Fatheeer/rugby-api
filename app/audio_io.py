import queue
import wave

import sounddevice as sd


class Recorder:
    def __init__(self, samplerate: int = 16000, channels: int = 1):
        self.samplerate = samplerate
        self.channels = channels
        self._queue = queue.Queue()
        self._stream = None
        self._frames = []

    def _callback(self, indata, frames, time_info, status):
        self._queue.put(bytes(indata))

    def start(self):
        self._frames = []
        self._queue = queue.Queue()
        self._stream = sd.RawInputStream(
            samplerate=self.samplerate,
            blocksize=4000,
            dtype="int16",
            channels=self.channels,
            callback=self._callback,
        )
        self._stream.start()

    def stop_and_save(self, path: str):
        if self._stream is None:
            raise RuntimeError("L'enregistrement n'a pas été démarré.")
        self._stream.stop()
        self._stream.close()
        self._stream = None

        while not self._queue.empty():
            self._frames.append(self._queue.get())

        with wave.open(path, "wb") as wf:
            wf.setnchannels(self.channels)
            wf.setsampwidth(2)
            wf.setframerate(self.samplerate)
            wf.writeframes(b"".join(self._frames))

        return path
