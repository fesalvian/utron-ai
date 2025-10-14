import sounddevice as sd
import queue
import vosk
import json
import sys
import os

# Caminho para o modelo
MODEL_PATH = os.path.join(os.path.dirname(__file__), "..", "models", "vosk-pt", "vosk-model-small-pt-0.3")

if not os.path.exists(MODEL_PATH):
    print("❌ Modelo Vosk não encontrado!")
    sys.exit(1)

# Carrega modelo
print("🔊 Iniciando teste de microfone e reconhecimento de voz...")
model = vosk.Model(MODEL_PATH)
rec = vosk.KaldiRecognizer(model, 16000)

q = queue.Queue()

def callback(indata, frames, time, status):
    q.put(bytes(indata))

with sd.RawInputStream(samplerate=16000, blocksize=8000, dtype="int16",
                       channels=1, callback=callback):
    print("🎙️ Fale algo... (Ctrl+C para parar)\n")
    try:
        while True:
            data = q.get()
            if rec.AcceptWaveform(data):
                result = json.loads(rec.Result())
                if result.get("text"):
                    print("🗣️ Você disse:", result["text"])
            else:
                _ = rec.PartialResult()
    except KeyboardInterrupt:
        print("\n🛑 Encerrando teste.")
