import json
import logging
from typing import Dict, Any, List, Optional
from backend.config import settings

logger = logging.getLogger(__name__)

class LLMService:
    def __init__(self):
        self.groq_api_key = settings.GROQ_API_KEY
        self.gemini_api_key = settings.GEMINI_API_KEY
        self.groq_model = settings.GROQ_MODEL
        self.gemini_model = settings.GEMINI_MODEL

    def generate_answer(
        self,
        system_prompt: str,
        user_prompt: str,
        json_output: bool = True
    ) -> Dict[str, Any]:
        """
        Generates a response using Groq as primary provider and Gemini as fallback.
        Returns parsed JSON dictionary.
        """
        errors = []

        # 1. Try Groq Primary
        if self.groq_api_key and self.groq_api_key.strip():
            try:
                res = self._call_groq(system_prompt, user_prompt, json_output)
                return res
            except Exception as e:
                logger.warning(f"Groq API call failed: {e}. Attempting fallback to Gemini...")
                errors.append(f"Groq error: {str(e)}")
        else:
            errors.append("Groq API key not configured.")

        # 2. Try Gemini Fallback
        if self.gemini_api_key and self.gemini_api_key.strip():
            try:
                res = self._call_gemini(system_prompt, user_prompt, json_output)
                return res
            except Exception as e:
                logger.error(f"Gemini API call failed: {e}")
                errors.append(f"Gemini error: {str(e)}")
        else:
            errors.append("Gemini API key not configured.")

        # 3. If both providers fail or are missing API keys
        return {
            "answerable": False,
            "answer": "Unable to generate response because LLM API keys (GROQ_API_KEY / GEMINI_API_KEY) are missing or invalid in environment settings.",
            "key_points": [],
            "sources": [],
            "evidence_strength": "none",
            "provider_error": " | ".join(errors)
        }

    def _call_groq(self, system_prompt: str, user_prompt: str, json_output: bool) -> Dict[str, Any]:
        from groq import Groq
        client = Groq(api_key=self.groq_api_key)

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]

        kwargs = {
            "model": self.groq_model,
            "messages": messages,
            "temperature": 0.1
        }
        if json_output:
            kwargs["response_format"] = {"type": "json_object"}

        response = client.chat.completions.create(**kwargs)
        content = response.choices[0].message.content

        if json_output:
            return self._clean_and_parse_json(content)
        return {"answer": content}

    def _call_gemini(self, system_prompt: str, user_prompt: str, json_output: bool) -> Dict[str, Any]:
        from google import genai
        client = genai.Client(api_key=self.gemini_api_key)

        full_prompt = f"{system_prompt}\n\nUser Question:\n{user_prompt}"
        if json_output:
            full_prompt += "\n\nProvide response strictly as valid JSON matching requested format."

        config = {"temperature": 0.1}
        if json_output:
            config["response_mime_type"] = "application/json"

        response = client.models.generate_content(
            model=self.gemini_model,
            contents=full_prompt,
            config=config
        )
        text = response.text

        if json_output:
            return self._clean_and_parse_json(text)
        return {"answer": text}

    def _clean_and_parse_json(self, raw_text: str) -> Dict[str, Any]:
        """Cleans Markdown code block wrappers and parses JSON."""
        cleaned = raw_text.strip()
        if cleaned.startswith("```json"):
            cleaned = cleaned[7:]
        elif cleaned.startswith("```"):
            cleaned = cleaned[3:]
        if cleaned.endswith("```"):
            cleaned = cleaned[:-3]
        cleaned = cleaned.strip()

        try:
            return json.loads(cleaned)
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON from LLM output: {e}. Raw: {raw_text[:200]}")
            return {
                "answerable": True,
                "answer": raw_text,
                "key_points": [],
                "sources": [],
                "evidence_strength": "medium"
            }
