# robot_core/audio_io.py
import queue
import sounddevice as sd
import numpy as np
from config import SAMPLE_RATE, CHANNELS, FRAME_MS

FRAME_SAMPLES = int(SAMPLE_RATE * FRAME_MS / 1000)

class AudioStream:
    def __init__(self):
        self.q = queue.Queue()

    def _callback(self, indata, frames, time, status):
        if status:
            pass
        mono = indata[:, 0]
        self.q.put(mono.copy())

    def start(self):
        self.stream = sd.InputStream(
            channels=CHANNELS,
            samplerate=SAMPLE_RATE,
            dtype='int16',
            blocksize=FRAME_SAMPLES,
            callback=self._callback
        )
        self.stream.start()

    def read_frame(self):
        data = self.q.get()
        if len(data) < FRAME_SAMPLES:
            pad = np.zeros(FRAME_SAMPLES - len(data), dtype=np.int16)
            data = np.concatenate([data, pad])
        else:
            data = data[:FRAME_SAMPLES]
        return data.tobytes()

    def stop(self):
        self.stream.stop()
        self.stream.close()

