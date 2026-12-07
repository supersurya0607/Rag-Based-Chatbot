import re
from langdetect import detect, DetectorFactory

# Enforce deterministic language detection
DetectorFactory.seed = 0

LANGUAGE_MAP = {
    "en": "English",
    "hi": "Hindi",
    "ta": "Tamil",
    "te": "Telugu",
    "kn": "Kannada",
    "ml": "Malayalam",
    "mr": "Marathi",
    "bn": "Bengali",
    "gu": "Gujarati",
    "es": "Spanish",
    "fr": "French",
    "de": "German",
    "zh-cn": "Chinese",
    "zh": "Chinese",
    "ja": "Japanese",
    "ar": "Arabic",
    "ru": "Russian",
    "pt": "Portuguese"
}

class LanguageService:
    @staticmethod
    def detect_language(text: str) -> tuple[str, str]:
        """
        Detects language ISO code and human-readable name.
        Uses Unicode script regex for Indian languages + langdetect fallback.
        """
        if not text or not text.strip():
            return "en", "English"

        # Unicode script detection for Indic languages
        if re.search(r'[\u0900-\u097F]', text):
            return "hi", "Hindi"  # Devanagari script (Hindi/Marathi)
        if re.search(r'[\u0B80-\u0BFF]', text):
            return "ta", "Tamil"
        if re.search(r'[\u0C00-\u0C7F]', text):
            return "te", "Telugu"
        if re.search(r'[\u0C80-\u0CFF]', text):
            return "kn", "Kannada"
        if re.search(r'[\u0D00-\u0D7F]', text):
            return "ml", "Malayalam"
        if re.search(r'[\u0980-\u09FF]', text):
            return "bn", "Bengali"

        try:
            code = detect(text)
            name = LANGUAGE_MAP.get(code, "English")
            return code, name
        except Exception:
            return "en", "English"
