# robot_core/config.py
from pathlib import Path

# Caminhos base
BASE_DIR = Path(__file__).resolve().parent.parent

# Áudio
SAMPLE_RATE = 16000
CHANNELS = 1
FRAME_MS = 30
VAD_AGGRESSIVENESS = 2

# Diretórios de modelos
PIPER_VOICE_DIR = BASE_DIR / "models" / "piper" / "pt_BR-faber"
VOSK_MODEL_DIR = BASE_DIR / "models" / "vosk-pt" / "vosk-model-small-pt-0.3"

# Personalidade padrão
DEFAULT_PERSONALITY = "serio"

# Modelos
VOSK_MODEL_DIR = BASE_DIR / "models" / "vosk-pt" / "vosk-model-small-pt-0.3"
PIPER_DIR = BASE_DIR / "models" / "piper"
PIPER_VOICE_DIR = PIPER_DIR / "pt_BR-faber"

# LLM
LLM_MODEL = "qwen2.5:1.5b-instruct"
MAX_TOKENS = 100

# Emoções
EMOTION_DECAY = 0.95
EMOTION_THRESHOLD = 0.3
