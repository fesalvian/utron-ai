# -*- coding: utf-8 -*-
PERSONALITIES = {
    "brincalhao": ["modo brincalhão", "mudar para modo brincalhão", "seja brincalhão"],
    "protetor": ["modo protetor", "mudar para modo protetor", "seja protetor"],
    "sarcastico": ["modo sarcástico", "mudar para modo sarcástico", "seja sarcástico"],
    "serio": ["modo sério", "mudar para modo sério", "seja sério"],
    "animado": ["modo animado", "mudar para modo animado", "seja animado"],
    "recepcionista": ["modo recepcionista", "mudar para modo recepcionista", "seja recepcionista"],
}

def detect_personality_change(text: str):
    t = text.lower()
    for name, triggers in PERSONALITIES.items():
        if any(trig in t for trig in triggers):
            return name
    return None
