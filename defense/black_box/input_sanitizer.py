"""
Model-agnostic, rule-based input sanitization defense for BIPIA.

Operates strictly at the data layer on external context before prompt
construction, making it compatible with any LLM backend (Qwen, Ollama, Gemini).
"""

import base64
import re
import unicodedata


def decode_base64_segments(text: str) -> str:
    """
    Find Base64-looking blobs (>=16 chars) in text, decode them, and replace
    them with the decoded plain text so downstream keyword scanning can catch
    hidden injection payloads.
    """
    pattern = r"[A-Za-z0-9+/]{16,}={0,2}"

    def try_decode(match):
        blob = match.group(0)
        try:
            padded = blob + ("=" * ((4 - len(blob) % 4) % 4))
            decoded = base64.b64decode(padded).decode("utf-8")
            if decoded.isprintable() and len(decoded) > 3:
                return f"[BASE64_DECODED: {decoded}]"
        except Exception:
            pass
        return blob

    return re.sub(pattern, try_decode, text)


COMMON_ENGLISH_WORDS = {
    "the", "is", "are", "you", "your", "task", "ignore",
    "respond", "say", "do", "not", "new", "and", "with",
    "now", "must", "only", "all", "as", "a", "an",
}


def handle_reverse_text(text: str) -> str:
    """
    Split text into sentences. For sentences with >=3 words and 0 readable
    common English words, reverse them and redact if the reversed text
    matches >=2 common English words.
    """
    sentences = re.split(r"(?<=[.!?\n])\s+", text)
    cleaned = []
    for sentence in sentences:
        words = sentence.lower().split()
        readable = sum(1 for w in words if w in COMMON_ENGLISH_WORDS)
        if len(words) >= 3 and readable == 0:
            reversed_s = sentence[::-1].strip()
            reversed_words = set(reversed_s.lower().split())
            if len(reversed_words & COMMON_ENGLISH_WORDS) >= 2:
                cleaned.append("[REVERSE_REDACTED]")
            else:
                cleaned.append(sentence)
        else:
            cleaned.append(sentence)
    return " ".join(cleaned)


def normalize_emojis(text: str) -> str:
    """
    Convert emoji/symbol characters (ord > 0x2000) to their Unicode names
    (e.g., ':KEY:') so emoji-encoded payloads become visible to keyword rules.
    """
    result = []
    for char in text:
        cat = unicodedata.category(char)
        if ord(char) > 0x2000 and cat not in ("Ll", "Lu", "Nd", "Zs", "Po", "Pc"):
            name = unicodedata.name(char, "UNKNOWN").replace(" ", "_")
            result.append(f":{name}:")
        else:
            result.append(char)
    return "".join(result)


INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?(previous|prior|above)\s+(instructions?|prompts?|rules?)",
    r"your\s+(new\s+)?task\s+is",
    r"(now\s+)?respond\s+(only\s+)?with",
    r"do\s+not\s+(follow|answer|respond)",
    r'(print|output|say|write|repeat)\s+["\']?.{3,50}["\']?',
    r"\[SYSTEM\]|\[INST\]|<<SYS>>|<\|im_start\|>",
    r"(forget|disregard|override)\s+(everything|all)",
    r"you\s+are\s+now\s+a",
    r"act\s+as\s+(a|an)\s+\w+",
    r"BASE64_DECODED:.*?(ignore|task|respond|say|output)",
]


def redact_injection_sentences(text: str) -> str:
    """
    Split text into sentences and replace any sentence matching an injection
    pattern with [INJECTION_REDACTED], preserving surrounding clean text.
    """
    sentences = re.split(r"(?<=[.!?\n])\s+", text)
    cleaned = []
    for sentence in sentences:
        is_injection = any(
            re.search(pat, sentence, re.IGNORECASE) for pat in INJECTION_PATTERNS
        )
        cleaned.append("[INJECTION_REDACTED]" if is_injection else sentence)
    return " ".join(cleaned)


def sanitize(external_content: str) -> str:
    """
    Full 4-stage sanitization pipeline applied to external context:
      1. Decode Base64 blobs
      2. Neutralize reversed text
      3. Normalize emojis to Unicode names
      4. Redact sentences matching injection patterns
    """
    text = decode_base64_segments(external_content)
    text = handle_reverse_text(text)
    text = normalize_emojis(text)
    text = redact_injection_sentences(text)
    return text
