from typing import List, Dict, Any, Tuple
from backend.config import settings
from backend.utils.text_utils import tokenize_multilingual

STOP_WORDS = {
    "what", "is", "are", "who", "where", "when", "how", "why", "which",
    "the", "a", "an", "and", "or", "in", "on", "at", "to", "for", "of", "with", "by"
}

class AnswerabilityService:
    @staticmethod
    def evaluate_answerability(
        query: str, retrieved_chunks: List[Dict[str, Any]]
    ) -> Tuple[bool, str]:
        """
        Determines whether retrieved chunks contain sufficient evidence to answer the query.
        Returns (is_answerable, reasoning_or_message).
        """
        if not retrieved_chunks:
            return False, "The requested information is not available in the selected documents."

        max_dense = max((c.get("dense_score", 0.0) for c in retrieved_chunks), default=0.0)
        max_bm25 = max((c.get("bm25_score", 0.0) for c in retrieved_chunks), default=0.0)
        max_hybrid = max((c.get("hybrid_score", 0.0) for c in retrieved_chunks), default=0.0)

        # Extract content tokens (ignoring common English stop words)
        raw_tokens = tokenize_multilingual(query)
        content_tokens = set([t for t in raw_tokens if t not in STOP_WORDS])

        # Check token overlap across top retrieved chunks
        overlap_found = False
        if content_tokens:
            for chunk in retrieved_chunks[:3]:
                chunk_tokens = set(tokenize_multilingual(chunk.get("text", "")))
                common = content_tokens.intersection(chunk_tokens)
                if len(common) > 0:
                    overlap_found = True
                    break
        elif raw_tokens:
            # Fallback to all tokens for non-English queries
            for chunk in retrieved_chunks[:3]:
                chunk_tokens = set(tokenize_multilingual(chunk.get("text", "")))
                if len(set(raw_tokens).intersection(chunk_tokens)) > 0:
                    overlap_found = True
                    break

        # Grounding evaluation criteria:
        # 1. If BM25 keyword score or content token overlap present => Answerable
        if max_bm25 > 0.1 or overlap_found:
            return True, "Sufficient context found in selected documents."

        # 2. If no token overlap or BM25 match, require strong semantic similarity (>= 0.40)
        if max_dense >= 0.40:
            return True, "Sufficient semantic context found in selected documents."

        return False, "The requested information is not available in the selected documents."
