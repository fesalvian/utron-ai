# -*- coding: utf-8 -*-
import webrtcvad

class VAD:
    def __init__(self, aggressiveness: int = 2):
        self.vad = webrtcvad.Vad(aggressiveness)

    def is_speech(self, pcm_frame: bytes, sample_rate: int) -> bool:
        if not pcm_frame or len(pcm_frame) < 640:
            return False
        try:
            return self.vad.is_speech(pcm_frame, sample_rate)
        except Exception:
            return False
