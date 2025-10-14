# robot_core/main.py
import time
from config import SAMPLE_RATE, FRAME_MS, VAD_AGGRESSIVENESS, DEFAULT_PERSONALITY
from audio_io import AudioStream
from robot_core import tts
from vad import VAD
from stt import STT
from tts import TTS
from llm import LLM, build_system_prompt
from memory import Memory
from personality import detect_personality_change
from emotion import EmotionState
from utils import clean_reply


SILENCE_FRAMES_END = int(1000 / FRAME_MS)  # ~1 s de silêncio pra encerrar fala


def frames_to_pcm(frames):
    return b"".join(frames)


def listen_and_transcribe(stream: AudioStream, vad: VAD, stt: STT):
    """Escuta até detectar fala, grava até silêncio e retorna o texto reconhecido."""
    stt.reset()
    while True:
        frame = stream.read_frame()
        if vad.is_speech(frame, SAMPLE_RATE):
            break
    voiced, silence_count = [frame], 0
    while True:
        frame = stream.read_frame()
        if vad.is_speech(frame, SAMPLE_RATE):
            voiced.append(frame)
            silence_count = 0
        else:
            silence_count += 1
            if silence_count >= SILENCE_FRAMES_END:
                break
    text_parts, chunk = [], b""
    for f in voiced:
        chunk += f
        if len(chunk) >= int(SAMPLE_RATE * 0.5) * 2:
            partial = stt.transcribe_pcm(chunk)
            if partial:
                text_parts.append(partial)
            chunk = b""
    final = stt.final_result()
    if final:
        text_parts.append(final)
    return " ".join([t for t in text_parts if t]).strip()


def main():
    print("[🤖] Inicializando módulos...")
    mem, vad, stt, tts, llm, emo = Memory(), VAD(VAD_AGGRESSIVENESS), STT(), TTS(), LLM(), EmotionState()
    personality = mem.get_kv("personality", DEFAULT_PERSONALITY)
    user_name = mem.get_kv("user_name", "usuário")

    stream = AudioStream()
    stream.start()
    print("[🎧] Robô pronto e escutando... Fale comigo!")

    try:
        while True:
            user_text = listen_and_transcribe(stream, vad, stt)
            if not user_text:
                continue
            print(f"[🗣️ Você]: {user_text}")
            mem.add_history("user", user_text)

            new_p = detect_personality_change(user_text)
            if new_p:
                personality = new_p
                mem.save_kv("personality", personality)
                reply = f"Mudei para o modo {personality}."
                print(f"[🤖]: {reply}")
                tts.speak(reply)
                mem.add_history("assistant", reply)
                continue

            lt = user_text.lower()
            if "meu nome é" in lt or "me chamo" in lt:
                nome = user_text.split()[-1].strip(",.!?").title()
                mem.save_kv("user_name", nome)
                reply = f"Prazer, {nome}! Vou lembrar disso."
                print(f"[🤖]: {reply}")
                tts.speak(reply)
                mem.add_history("assistant", reply)
                emo.update_from_text(user_text)
                emo.decay()
                continue

            emo.update_from_text(user_text)
            emo.decay()

            sys_prompt = build_system_prompt(personality, emo.hint())
            history = mem.recent_history(6)
            ctx = "\n".join([f"{r.upper()}: {t}" for (r, t) in history])
            user_with_ctx = f"[Contexto recente]\n{ctx}\n\n[Usuário ({user_name})]\n{user_text}"

            answer = llm.infer(sys_prompt, user_with_ctx) or "Certo."
            clean_answer = clean_reply(answer) or "Certo."
            print(f"[🤖]: {clean_answer}")
            tts.speak(clean_answer)
            mem.add_history("assistant", clean_answer)

    except KeyboardInterrupt:
        print("\n[🛑] Encerrando robô...")
    finally:
        stream.stop()


if __name__ == "__main__":
    main()
