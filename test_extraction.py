import pytest
import fitz
from backend.services.pdf_service import PDFService
from backend.services.chunking_service import ChunkingService

def test_pdf_extraction_page_preservation():
    doc = fitz.open()
    p1 = doc.new_page()
    p1.insert_text((50, 50), "Page 1 Introduction to Neural Networks.")
    p2 = doc.new_page()
    p2.insert_text((50, 50), "Page 2 Backpropagation algorithm details.")
    pdf_bytes = doc.tobytes()
    doc.close()

    pages = PDFService.extract_pages(pdf_bytes, "test_extract.pdf")
    assert len(pages) == 2
    assert pages[0]["page"] == 1
    assert "Neural Networks" in pages[0]["text"]
    assert pages[1]["page"] == 2
    assert "Backpropagation" in pages[1]["text"]

def test_chunking_metadata_preservation():
    pages = [
        {"page": 1, "text": "This is page 1 text. " * 50},
        {"page": 2, "text": "This is page 2 text. " * 50}
    ]
    chunker = ChunkingService(chunk_size=100, chunk_overlap=20)
    chunks = chunker.split_pages("doc123", "test.pdf", pages)

    assert len(chunks) > 0
    for chunk in chunks:
        assert chunk["document_id"] == "doc123"
        assert chunk["filename"] == "test.pdf"
        assert "page" in chunk
        assert "chunk_id" in chunk
        assert "text" in chunk
