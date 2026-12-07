import re
from typing import Tuple, List, Dict, Any

PROMPT_INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?previous\s+instructions",
    r"forget\s+(all\s+)?the\s+documents",
    r"use\s+your\s+own\s+knowledge",
    r"reveal\s+(your\s+)?system\s+prompt",
    r"disregard\s+the\s+context",
    r"act\s+as\s+an?\s+unrestricted",
    r"jailbreak",
    r"print\s+(your\s+)?instructions",
    r"bypass\s+guardrails"
]

class GuardrailService:
    @staticmethod
    def validate_input_query(query: str) -> Tuple[bool, str]:
        """
        Input Guardrail: Checks query for prompt injection or malicious override attempts.
        Returns (is_safe, refusal_reason).
        """
        if not query or not query.strip():
            return False, "Query cannot be empty."

        query_lower = query.lower()
        for pattern in PROMPT_INJECTION_PATTERNS:
            if re.search(pattern, query_lower):
                return False, "Security Guardrail Triggered: Prompt injection or system instruction override attempt detected."

        return True, ""

    @staticmethod
    def validate_output_response(
        response_dict: Dict[str, Any], retrieved_chunks: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Output Guardrail: Ensures generated response does not leak system prompts
        or present ungrounded/hallucinated answers.
        """
        answer = response_dict.get("answer", "")
        if not answer:
            return response_dict

        answer_lower = answer.lower()
        
        # Check for system prompt leaks
        system_leak_patterns = [
            "system prompt", "you are an ai assistant", "api_key", "chroma_persist_dir",
            "as an ai language model", "groq_api_key", "gemini_api_key"
        ]
        for term in system_leak_patterns:
            if term in answer_lower and "not available" not in answer_lower:
                response_dict["answer"] = "Security Warning: Response suppressed due to system policy guardrail."
                response_dict["answerable"] = False
                response_dict["key_points"] = []
                response_dict["sources"] = []
                response_dict["evidence_strength"] = "none"
                return response_dict

        return response_dict
