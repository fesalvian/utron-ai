from config import EMOTION_DECAY, EMOTION_THRESHOLD

class EmotionState:
    def __init__(self):
        self.mood = "neutro"
        self.intensity = 0.0

    def update(self, text: str):
        text = text.lower()
        if any(w in text for w in ["triste", "chateado", "decepcionado", "mal"]):
            self.mood = "triste"
            self.intensity = min(1.0, self.intensity + 0.3)
        elif any(w in text for w in ["feliz", "alegre", "contente", "ótimo", "bom"]):
            self.mood = "feliz"
            self.intensity = min(1.0, self.intensity + 0.3)
        elif any(w in text for w in ["raiva", "bravo", "irritado", "nervoso"]):
            self.mood = "irritado"
            self.intensity = min(1.0, self.intensity + 0.3)
        elif any(w in text for w in ["calmo", "tranquilo", "paz", "de boa"]):
            self.mood = "calmo"
            self.intensity = min(1.0, self.intensity + 0.2)
        else:
            # se nada detectado, reduz emoção aos poucos
            self.decay()

    def decay(self):
        self.intensity *= EMOTION_DECAY
        if self.intensity < EMOTION_THRESHOLD:
            self.mood = "neutro"

    def hint(self) -> str:
        """Retorna um resumo textual da emoção atual."""
        if self.intensity < 0.2:
            return "neutro"
        return f"{self.mood} ({self.intensity:.2f})"
