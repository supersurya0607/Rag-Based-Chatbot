import pytest
from backend.services.vector_service import VectorService
from backend.services.bm25_service import BM25Service
from backend.services.retrieval_service import RetrievalService

@pytest.fixture
def mock_retrieval_data():
    doc1_chunks = [
        {"document_id": "doc1", "filename": "quantum.pdf", "page": 1, "chunk_id": "doc1_p1_c1", "text": "Quantum computing uses qubits for quantum entanglement and superposition."},
        {"document_id": "doc1", "filename": "quantum.pdf", "page": 2, "chunk_id": "doc1_p2_c1", "text": "Superconducting circuits are used to realize quantum processors."}
    ]
    doc2_chunks = [
        {"document_id": "doc2", "filename": "cricket.pdf", "page": 1, "chunk_id": "doc2_p1_c1", "text": "Cricket is a bat-and-ball game played between two teams of eleven players."}
    ]
    return doc1_chunks, doc2_chunks

def test_dense_bm25_hybrid_retrieval_and_filtering(mock_retrieval_data):
    doc1_chunks, doc2_chunks = mock_retrieval_data
    
    vec_service = VectorService()
    bm25_service = BM25Service()

    vec_service.add_chunks(doc1_chunks + doc2_chunks)
    bm25_service.add_chunks(doc1_chunks + doc2_chunks)

    retriever = RetrievalService(vector_service=vec_service, bm25_service=bm25_service)

    # Search quantum in doc1 only
    results_doc1 = retriever.hybrid_search("What are qubits and superposition?", document_ids=["doc1"])
    assert len(results_doc1) > 0
    assert all(r["document_id"] == "doc1" for r in results_doc1)
    assert "qubits" in results_doc1[0]["text"].lower()

    # Search quantum in doc2 only -> should return nothing or unrelated
    results_doc2 = retriever.hybrid_search("What are qubits?", document_ids=["doc2"])
    assert not any("qubits" in r["text"].lower() for r in results_doc2)

    # Cleanup
    vec_service.delete_document_chunks("doc1")
    vec_service.delete_document_chunks("doc2")
    bm25_service.delete_document_chunks("doc1")
    bm25_service.delete_document_chunks("doc2")
