# -*- coding: utf-8 -*-
import subprocess
import numpy as np
import sounddevice as sd
import json
from pathlib import Path
from config import PIPER_VOICE_DIR


class TTS:
    def __init__(self):
        self.piper_exe = PIPER_VOICE_DIR.parent / "piper.exe"
        self.voice_model = PIPER_VOICE_DIR / "model.onnx"
        self.config_file = PIPER_VOICE_DIR / "config.json"
        self.espeak_data = PIPER_VOICE_DIR.parent / "espeak-ng-data"

        self.use_piper = all([
            self.piper_exe.exists(),
            self.voice_model.exists(),
            self.config_file.exists(),
        ])

        if self.use_piper:
            try:
                cfg = json.loads(self.config_file.read_text(encoding="utf-8"))
                self.sample_rate = int(cfg.get("sample_rate", 22050))
            except Exception:
                self.sample_rate = 22050
        else:
            print("⚠️ Piper não encontrado. Usando fallback pyttsx3.")
            import pyttsx3
            self.engine = pyttsx3.init()

    def speak(self, text: str):
        text = (text or "").strip()
        if not text:
            return

        if self.use_piper:
            if not self._speak_with_piper(text):
                print("⚠️ Falha no Piper. Usando fallback pyttsx3.")
                self.engine.say(text)
                self.engine.runAndWait()
        else:
            self.engine.say(text)
            self.engine.runAndWait()

    def _speak_with_piper(self, text: str) -> bool:
        """
        Usa Piper para sintetizar fala e toca direto via sounddevice (sem arquivos).
        """
        try:
            cmd = [
                str(self.piper_exe),
                "--model", str(self.voice_model),
                "--config", str(self.config_file),
                "--espeak_data", str(self.espeak_data),
                "--output_raw",
                "--quiet",
            ]

            process = subprocess.Popen(
                cmd,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )

            # Envia texto e coleta o áudio cru (PCM 16-bit)
            stdout_data, stderr_data = process.communicate(input=text.encode("utf-8"))

            if process.returncode != 0 or not stdout_data:
                err = stderr_data.decode(errors="ignore")
                print(f"❌ Piper falhou: {err.strip()}")
                return False

            # Converte para numpy e toca direto
            audio = np.frombuffer(stdout_data, dtype=np.int16)
            sd.play(audio, self.sample_rate, blocking=True)
            sd.stop()
            return True

        except Exception as e:
            print(f"❌ Erro no Piper: {e}")
            return False
