import re
from typing import List

def clean_text(text: str) -> str:
    if not text:
        return ""
    # Normalize whitespaces and remove control characters
    text = re.sub(r'[\r\n\t]+', ' ', text)
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

def tokenize_multilingual(text: str) -> List[str]:
    """Tokenize string for BM25 supporting Western and non-Western languages."""
    if not text:
        return []
    # Match words in Latin, Devanagari, Tamil, etc., or CJK chars
    tokens = re.findall(r'\w+', text.lower(), re.UNICODE)
    return [t for t in tokens if len(t) > 1]

def estimate_tokens(text: str) -> int:
    """Rough estimation of token count (~4 characters per token average)."""
    if not text:
        return 0
    return max(1, len(text) // 4)
