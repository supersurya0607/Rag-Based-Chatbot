from typing import List, Dict, Any
from backend.config import settings
from backend.services.vector_service import VectorService
from backend.services.bm25_service import BM25Service

class RetrievalService:
    def __init__(self, vector_service: VectorService = None, bm25_service: BM25Service = None):
        self.vector_service = vector_service or VectorService()
        self.bm25_service = bm25_service or BM25Service()

    def hybrid_search(
        self,
        query: str,
        document_ids: List[str],
        top_k: int = None
    ) -> List[Dict[str, Any]]:
        """
        Executes hybrid retrieval combining ChromaDB dense search & BM25 sparse search
        using Reciprocal Rank Fusion (RRF) and Score Normalization.
        Enforces strict document isolation to selected document_ids.
        """
        if not document_ids:
            return []

        k = top_k or settings.HYBRID_TOP_K
        fetch_k = max(k * 3, 10)

        # 1. Fetch dense results
        dense_results = self.vector_service.search(query, document_ids=document_ids, top_k=fetch_k)

        # 2. Fetch BM25 results
        bm25_results = self.bm25_service.search(query, document_ids=document_ids, top_k=fetch_k)

        # Map chunks by chunk_id
        chunk_map: Dict[str, Dict[str, Any]] = {}
        dense_ranks: Dict[str, int] = {}
        bm25_ranks: Dict[str, int] = {}

        for rank, item in enumerate(dense_results, start=1):
            cid = item["chunk_id"]
            chunk_map[cid] = item
            dense_ranks[cid] = rank

        for rank, item in enumerate(bm25_results, start=1):
            cid = item["chunk_id"]
            if cid not in chunk_map:
                chunk_map[cid] = item
            else:
                chunk_map[cid]["bm25_score"] = item.get("bm25_score", 0.0)
            bm25_ranks[cid] = rank

        if not chunk_map:
            return []

        # Reciprocal Rank Fusion (RRF) algorithm (k_rrf = 60)
        k_rrf = 60
        fused_results = []

        for cid, item in chunk_map.items():
            r_dense = dense_ranks.get(cid, 999)
            r_bm25 = bm25_ranks.get(cid, 999)

            rrf_score = (1.0 / (k_rrf + r_dense)) + (1.0 / (k_rrf + r_bm25))

            dense_score = item.get("dense_score", 0.0)
            bm25_score = item.get("bm25_score", 0.0)

            # Combined hybrid score (0.6 * dense + 0.4 * normalized bm25)
            hybrid_score = (0.7 * dense_score) + (0.3 * (1.0 / (1.0 + 1.0 / (bm25_score + 1e-5))))

            merged_item = {
                "chunk_id": cid,
                "document_id": item["document_id"],
                "filename": item["filename"],
                "page": item["page"],
                "text": item["text"],
                "dense_score": dense_score,
                "bm25_score": bm25_score,
                "rrf_score": rrf_score,
                "hybrid_score": max(rrf_score, hybrid_score)
            }
            fused_results.append(merged_item)

        # Sort descending by hybrid_score
        fused_results.sort(key=lambda x: x["hybrid_score"], reverse=True)
        return fused_results[:k]
