# robot_core/test_text_tts.py
import time
from tts import TTS
from llm import LLM, build_system_prompt
from memory import Memory
from emotion import EmotionState
from personality import detect_personality_change
from config import DEFAULT_PERSONALITY

print("🤖 Modo texto ativo — o robô vai pensar e falar com voz!\n")

mem = Memory()
tts = TTS()
llm = LLM()
emo = EmotionState()

personality = mem.get_kv("personality", DEFAULT_PERSONALITY)
user_name = mem.get_kv("user_name", "usuário")

while True:
    user_text = input("🧍 Você: ").strip()
    if user_text.lower() in ["sair", "exit", "quit"]:
        print("🛑 Encerrando modo texto.")
        break

    mem.add_history("user", user_text)

    # Detecta mudança de personalidade
    new_p = detect_personality_change(user_text)
    if new_p:
        personality = new_p
        mem.save_kv("personality", personality)
        reply = f"Mudei para o modo {personality}."
        print(f"🤖: {reply}")
        tts.speak(reply)
        continue

    # Aprende nome
    if "meu nome é" in user_text.lower() or "me chamo" in user_text.lower():
        nome = user_text.split()[-1].strip(",.!?").title()
        mem.save_kv("user_name", nome)
        reply = f"Prazer, {nome}! Vou lembrar disso."
        print(f"🤖: {reply}")
        tts.speak(reply)
        continue

    emo.update(user_text)

    sys_prompt = build_system_prompt(personality, emo.hint())

    # Contexto recente
    history = mem.recent_history(6)
    ctx = "\n".join([f"{r.upper()}: {t}" for (r, t) in history])
    user_with_ctx = f"[Contexto recente]\n{ctx}\n\n[Usuário ({user_name})]\n{user_text}"

    answer = llm.infer(sys_prompt, user_with_ctx) or "Certo."
    print(f"🤖: {answer}")

    tts.speak(answer)
    mem.add_history("assistant", answer)
