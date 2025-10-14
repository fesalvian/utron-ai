#robot_core/llm.py
from ollama import Client
from config import LLM_MODEL, MAX_TOKENS

SYSTEM_BASE = (
    "Você é um robô assistente offline chamado Utron. "
    "Fale sempre em português do Brasil, de forma natural, curiosa e simpática. "
    "REGRAS: "
    "1) Nunca escreva rótulos como 'ASSISTENTE:', 'USUÁRIO:' ou 'USER:'. "
    "2) Nunca fale em nome do usuário. "
    "3) Não use colchetes nem rubricas como [fala animada]. "
    "4) Responda com no máximo duas frases diretas, naturais e humanas. "
    "5) Você pode demonstrar curiosidade, emoção e leve humor, como se fosse um robô recém-nascido curioso sobre o mundo."
)

PERSONALITY_SYSTEMS = {
    "brincalhao": "Estilo brincalhão, com piadas leves e gírias sutis.",
    "protetor":   "Tom calmo e acolhedor, protetor e tranquilo.",
    "sarcastico": "Humor ácido e irônico, sem ser ofensivo.",
    "serio":      "Direto, técnico e sem rodeios.",
    "animado":    "Entusiasmado, rápido e otimista.",
    "recepcionista": "Educado e profissional, sempre gentil."
}

def build_system_prompt(personality: str, emotion_hint: str):
    p = PERSONALITY_SYSTEMS.get(personality, PERSONALITY_SYSTEMS["serio"])
    return f"{SYSTEM_BASE}\n{p}\nEmoção atual: {emotion_hint}"

class LLM:
    def __init__(self):
        self.client = Client()

    def infer(self, system_prompt: str, user_text: str) -> str:
        try:
            response = self.client.chat(
                model=LLM_MODEL,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_text},
                ],
                options={"num_predict": MAX_TOKENS},
            )
            return (response.get("message", {}) or {}).get("content", "").strip()
        except Exception as e:
            return f"[Erro LLM] {e}"
