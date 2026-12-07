import io
import pytest
import fitz  # PyMuPDF
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)

def create_sample_pdf_bytes(text_content: str = "Sample RAG document test text.") -> bytes:
    doc = fitz.open()
    page = doc.new_page()
    page.insert_textbox(fitz.Rect(50, 50, 550, 750), text_content)
    pdf_bytes = doc.tobytes()
    doc.close()
    return pdf_bytes

def test_valid_pdf_upload():
    pdf_bytes = create_sample_pdf_bytes("Machine learning is a field of artificial intelligence.")
    files = {"file": ("test_ml.pdf", pdf_bytes, "application/pdf")}
    response = client.post("/api/documents/upload", files=files)
    assert response.status_code == 201
    data = response.json()
    assert "document_id" in data
    assert data["filename"] == "test_ml.pdf"
    assert data["status"] == "ready"
    
    # Clean up test document
    doc_id = data["document_id"]
    client.delete(f"/api/documents/{doc_id}")

def test_invalid_file_rejection():
    files = {"file": ("test.txt", b"This is plain text, not a PDF.", "text/plain")}
    response = client.post("/api/documents/upload", files=files)
    assert response.status_code == 400
    assert "Invalid file type" in response.json()["detail"]

def test_corrupted_pdf_rejection():
    files = {"file": ("corrupted.pdf", b"%PDF-1.4 corrupted binary junk bytes", "application/pdf")}
    response = client.post("/api/documents/upload", files=files)
    assert response.status_code in [400, 500]

def test_multi_document_upload():
    pdf1 = create_sample_pdf_bytes("Doc 1 content about solar energy.")
    pdf2 = create_sample_pdf_bytes("Doc 2 content about wind turbines.")
    
    r1 = client.post("/api/documents/upload", files={"file": ("doc1.pdf", pdf1, "application/pdf")})
    r2 = client.post("/api/documents/upload", files={"file": ("doc2.pdf", pdf2, "application/pdf")})
    
    assert r1.status_code == 201
    assert r2.status_code == 201
    assert r1.json()["document_id"] != r2.json()["document_id"]

    # Clean up test documents
    client.delete(f"/api/documents/{r1.json()['document_id']}")
    client.delete(f"/api/documents/{r2.json()['document_id']}")
