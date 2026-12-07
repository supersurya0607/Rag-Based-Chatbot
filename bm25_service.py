import os
import json
from typing import List, Dict, Any
from rank_bm25 import BM25Okapi
from backend.config import settings
from backend.utils.text_utils import tokenize_multilingual

class BM25Service:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(BM25Service, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if getattr(self, "_initialized", False):
            return
        self.store_file = os.path.join(settings.METADATA_DIR, "bm25_store.json")
        self.chunks: List[Dict[str, Any]] = []
        self.corpus_tokens: List[List[str]] = []
        self.bm25: BM25Okapi | None = None
        self._load_store()
        self._initialized = True

    def _load_store(self) -> None:
        if os.path.exists(self.store_file):
            try:
                with open(self.store_file, "r", encoding="utf-8") as f:
                    self.chunks = json.load(f)
                self._rebuild_index()
            except Exception:
                self.chunks = []
                self.bm25 = None

    def _save_store(self) -> None:
        try:
            with open(self.store_file, "w", encoding="utf-8") as f:
                json.dump(self.chunks, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def _rebuild_index(self) -> None:
        if not self.chunks:
            self.bm25 = None
            self.corpus_tokens = []
            return

        self.corpus_tokens = [tokenize_multilingual(c["text"]) for c in self.chunks]
        cleaned_corpus = [tokens if tokens else ["__empty__"] for tokens in self.corpus_tokens]
        self.bm25 = BM25Okapi(cleaned_corpus)

    def add_chunks(self, chunks: List[Dict[str, Any]]) -> None:
        """Adds new document chunks to BM25 index."""
        if not chunks:
            return

        existing_ids = {c["chunk_id"] for c in self.chunks}
        new_chunks = [c for c in chunks if c["chunk_id"] not in existing_ids]

        if not new_chunks:
            return

        self.chunks.extend(new_chunks)
        self._rebuild_index()
        self._save_store()

    def search(
        self, query: str, document_ids: List[str], top_k: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Performs BM25 keyword search filtered by document_ids.
        Returns matched chunks with BM25 score.
        """
        if not self.bm25 or not self.chunks or not document_ids:
            return []

        query_tokens = tokenize_multilingual(query)
        if not query_tokens:
            return []

        scores = self.bm25.get_scores(query_tokens)

        doc_id_set = set(document_ids)
        scored_results = []

        for idx, score in enumerate(scores):
            chunk = self.chunks[idx]
            if chunk["document_id"] in doc_id_set and score > 0:
                scored_results.append({
                    "chunk_id": chunk["chunk_id"],
                    "document_id": chunk["document_id"],
                    "filename": chunk["filename"],
                    "page": int(chunk["page"]),
                    "text": chunk["text"],
                    "bm25_score": float(score)
                })

        scored_results.sort(key=lambda x: x["bm25_score"], reverse=True)
        return scored_results[:top_k]

    def delete_document_chunks(self, document_id: str) -> None:
        """Removes document chunks from BM25 store and rebuilds index."""
        self.chunks = [c for c in self.chunks if c["document_id"] != document_id]
        self._rebuild_index()
        self._save_store()
