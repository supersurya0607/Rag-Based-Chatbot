import pytest
from backend.services.language_service import LanguageService

def test_language_detection():
    code_en, name_en = LanguageService.detect_language("What is machine learning?")
    assert code_en == "en"
    assert name_en == "English"

    code_hi, name_hi = LanguageService.detect_language("मशीन लर्निंग क्या है?")
    assert code_hi == "hi"
    assert name_hi == "Hindi"

    code_ta, name_ta = LanguageService.detect_language("இயந்திர கற்றல் என்றால் என்ன?")
    assert code_ta == "ta"
    assert name_ta == "Tamil"
