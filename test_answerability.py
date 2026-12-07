import pytest
from backend.services.answerability_service import AnswerabilityService

def test_answerability_evaluation():
    retrieved = [
        {"dense_score": 0.85, "bm25_score": 5.2, "hybrid_score": 0.7, "text": "Photosynthesis is the process by which plants turn light into energy."}
    ]
    is_ans, msg = AnswerabilityService.evaluate_answerability("How do plants make energy?", retrieved)
    assert is_ans is True

def test_unanswerable_evaluation():
    retrieved = [
        {"dense_score": 0.10, "bm25_score": 0.0, "hybrid_score": 0.005, "text": "Photosynthesis is the process by which plants turn light into energy."}
    ]
    is_ans, msg = AnswerabilityService.evaluate_answerability("Who won the 2011 Cricket World Cup?", retrieved)
    assert is_ans is False
    assert "not available" in msg.lower()
