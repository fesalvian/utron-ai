# robot_core/utils.py
import re


def strip_empty_lines(s: str):
    return "\n".join([l for l in s.splitlines() if l.strip()])

LABEL_RX = re.compile(r"(?im)^\s*(assistant[e]?|assistente|assistent|ai|bot|sistema)\s*[:：-]\s*", re.IGNORECASE)
BRACKETS_RX = re.compile(r"\[[^\]]+\]")        # remove [rubricas]
MULTISPACE_RX = re.compile(r"\s{2,}")

def clean_reply(text: str) -> str:
    if not text:
        return ""
    # remove prefixos tipo "ASSISTENTE:", "ASSISTENT:", "USER:", etc.
    text = re.sub(r"(?im)^\s*(ASSISTENT[EA]?|USER|USUÁRIO|SISTEMA|BOT)\s*[:：-]\s*", "", text)
    # remove rubricas [assim]
    text = re.sub(r"\[[^\]]+\]", "", text)
    # remove repetições tipo "USER:" no meio do texto
    text = re.sub(r"(?im)\b(USER|USUÁRIO)\s*[:：-]\s*", "", text)
    # remove duplos espaços
    text = re.sub(r"\s{2,}", " ", text)
    return text.strip()
