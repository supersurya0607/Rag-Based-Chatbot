from typing import List, Dict, Any, Tuple
from backend.models.response_models import SourceCitation

class CitationService:
    @staticmethod
    def build_citations(retrieved_chunks: List[Dict[str, Any]]) -> Tuple[List[SourceCitation], str]:
        """
        Builds page-level citations from retrieved chunks and evaluates evidence strength.
        Returns (citations_list, evidence_strength).
        """
        if not retrieved_chunks:
            return [], "none"

        seen_keys = set()
        citations = []
        scores = []

        for chunk in retrieved_chunks:
            doc = chunk.get("filename", "")
            page = int(chunk.get("page", 1))
            cid = chunk.get("chunk_id", "")
            snippet = chunk.get("text", "")[:200] + "..." if chunk.get("text") else ""
            score = chunk.get("hybrid_score", chunk.get("dense_score", 0.0))

            key = (doc, page)
            if key not in seen_keys:
                seen_keys.add(key)
                citations.append(SourceCitation(
                    document=doc,
                    page=page,
                    chunk_id=cid,
                    snippet=snippet
                ))
            scores.append(score)

        max_score = max(scores, default=0.0)
        if max_score >= 0.5 or len(retrieved_chunks) >= 3:
            strength = "high"
        elif max_score >= 0.25:
            strength = "medium"
        elif max_score > 0.0:
            strength = "low"
        else:
            strength = "none"

        return citations, strength
