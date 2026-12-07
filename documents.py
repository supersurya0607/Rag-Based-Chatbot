from fastapi import APIRouter, UploadFile, File, HTTPException, status
from typing import List
from backend.models.response_models import (
    UploadResponse, DocumentListResponse, DocumentInfo, StatusResponse
)
from backend.services.document_service import DocumentService

router = APIRouter(prefix="/api/documents", tags=["Documents"])
doc_service = DocumentService()

@router.post("/upload", response_model=UploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(file: UploadFile = File(...)):
    """
    Accepts PDF upload, validates format, extracts page text, chunks, computes embeddings,
    and indexes document for RAG retrieval.
    """
    filename = file.filename or "uploaded.pdf"
    if not filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid file type for '{filename}'. Only PDF files are supported."
        )

    try:
        content = await file.read()
        if len(content) == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Uploaded file '{filename}' is empty (0 bytes)."
            )

        metadata = doc_service.process_and_store_pdf(content, filename)
        doc_info = DocumentInfo(**metadata)

        return UploadResponse(
            document_id=doc_info.document_id,
            filename=doc_info.filename,
            status="ready",
            message="Document successfully uploaded, processed, and indexed.",
            metadata=doc_info
        )

    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(ve))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Document processing failed: {str(e)}"
        )

@router.get("", response_model=DocumentListResponse)
async def list_documents():
    """Lists all uploaded documents and their indexing metadata."""
    docs = doc_service.list_documents()
    document_infos = [DocumentInfo(**d) for d in docs]
    return DocumentListResponse(documents=document_infos)

@router.get("/{document_id}/status", response_model=StatusResponse)
async def get_document_status(document_id: str):
    """Retrieves current processing status and page/chunk count for a document."""
    metadata = doc_service.get_document_status(document_id)
    if not metadata:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Document with ID '{document_id}' not found."
        )
    doc_info = DocumentInfo(**metadata)
    return StatusResponse(
        document_id=document_id,
        status=doc_info.status,
        metadata=doc_info
    )

@router.delete("/{document_id}", status_code=status.HTTP_200_OK)
async def delete_document(document_id: str):
    """Deletes uploaded document file, vector embeddings, BM25 indices, and metadata."""
    metadata = doc_service.get_document_status(document_id)
    if not metadata:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Document with ID '{document_id}' not found."
        )
    
    doc_service.delete_document(document_id)
    return {
        "document_id": document_id,
        "message": f"Document '{metadata.get('filename')}' and associated vector indexes successfully deleted."
    }
