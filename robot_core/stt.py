# -*- coding: utf-8 -*-
import json
from vosk import Model, KaldiRecognizer
from config import VOSK_MODEL_DIR, SAMPLE_RATE

class STT:
    def __init__(self):
        self.model = Model(str(VOSK_MODEL_DIR))
        self.rec = KaldiRecognizer(self.model, SAMPLE_RATE)

    def transcribe_pcm(self, pcm_bytes: bytes):
        if self.rec.AcceptWaveform(pcm_bytes):
            res = json.loads(self.rec.Result())
            return res.get("text", "").strip()
        return ""

    def final_result(self):
        res = json.loads(self.rec.FinalResult())
        return res.get("text", "").strip()

    def reset(self):
        self.rec = KaldiRecognizer(self.model, SAMPLE_RATE)
