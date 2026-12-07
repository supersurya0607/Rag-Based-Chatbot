import chromadb
from chromadb.config import Settings as ChromaSettings
from typing import List, Dict, Any
from backend.config import settings
from backend.services.embedding_service import EmbeddingService

class VectorService:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(VectorService, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if getattr(self, "_initialized", False):
            return
        self.client = chromadb.PersistentClient(
            path=settings.CHROMA_PERSIST_DIR,
            settings=ChromaSettings(allow_reset=True, anonymized_telemetry=False)
        )
        self.collection_name = "multilingual_rag_chunks"
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            metadata={"hnsw:space": "cosine"}
        )
        self.embedding_service = EmbeddingService()
        self._initialized = True

    def add_chunks(self, chunks: List[Dict[str, Any]]) -> None:
        """Stores chunk embeddings and metadata in ChromaDB."""
        if not chunks:
            return

        ids = [c["chunk_id"] for c in chunks]
        texts = [c["text"] for c in chunks]
        metadatas = [
            {
                "document_id": c["document_id"],
                "filename": c["filename"],
                "page": int(c["page"]),
                "chunk_id": c["chunk_id"]
            }
            for c in chunks
        ]

        embeddings = self.embedding_service.embed_texts(texts, is_query=False)

        self.collection.add(
            ids=ids,
            embeddings=embeddings,
            documents=texts,
            metadatas=metadatas
        )

    def search(
        self, query: str, document_ids: List[str], top_k: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Dense vector search filtered by document_ids.
        Returns matches with distance and score (1 - distance).
        """
        if not document_ids:
            return []

        query_embedding = self.embedding_service.embed_query(query)

        where_clause = {}
        if len(document_ids) == 1:
            where_clause = {"document_id": document_ids[0]}
        else:
            where_clause = {"document_id": {"$in": document_ids}}

        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            where=where_clause,
            include=["documents", "metadatas", "distances"]
        )

        search_results = []
        if results and results.get("ids") and len(results["ids"][0]) > 0:
            ids = results["ids"][0]
            documents = results["documents"][0]
            metadatas = results["metadatas"][0]
            distances = results["distances"][0]

            for chunk_id, doc_text, meta, dist in zip(ids, documents, metadatas, distances):
                score = max(0.0, float(1.0 - dist))
                search_results.append({
                    "chunk_id": chunk_id,
                    "document_id": meta["document_id"],
                    "filename": meta["filename"],
                    "page": int(meta["page"]),
                    "text": doc_text,
                    "dense_score": score,
                    "distance": float(dist)
                })

        return search_results

    def delete_document_chunks(self, document_id: str) -> None:
        """Deletes all vector embeddings associated with a document_id."""
        try:
            self.collection.delete(where={"document_id": document_id})
        except Exception:
            pass
