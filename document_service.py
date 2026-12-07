import os
import datetime
from typing import Dict, Any, List, Optional
from backend.services.pdf_service import PDFService
from backend.services.chunking_service import ChunkingService
from backend.services.vector_service import VectorService
from backend.services.bm25_service import BM25Service
from backend.utils.file_utils import (
    save_uploaded_file, save_document_metadata,
    get_document_metadata, list_all_metadata, delete_document_files
)

class DocumentService:
    def __init__(
        self,
        vector_service: VectorService = None,
        bm25_service: BM25Service = None
    ):
        self.vector_service = vector_service or VectorService()
        self.bm25_service = bm25_service or BM25Service()
        self.chunker = ChunkingService()

    def process_and_store_pdf(self, file_bytes: bytes, filename: str) -> Dict[str, Any]:
        """
        Orchestrates full ingestion pipeline: PDF validation -> text extraction ->
        chunking -> vector embedding -> BM25 indexing -> metadata saving.
        """
        # 1. Save file to uploads directory
        doc_id, filepath = save_uploaded_file(file_bytes, filename)

        try:
            # 2. Extract pages using PyMuPDF
            pages = PDFService.extract_pages(file_bytes, filename)
            total_pages = len(pages)

            # 3. Recursive chunking
            chunks = self.chunker.split_pages(doc_id, filename, pages)
            total_chunks = len(chunks)

            # 4. Dense vector storage in ChromaDB
            self.vector_service.add_chunks(chunks)

            # 5. Sparse BM25 index update
            self.bm25_service.add_chunks(chunks)

            # 6. Save document metadata
            metadata = {
                "document_id": doc_id,
                "filename": filename,
                "filepath": filepath,
                "file_size": len(file_bytes),
                "upload_timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                "total_pages": total_pages,
                "total_chunks": total_chunks,
                "status": "ready"
            }
            save_document_metadata(doc_id, metadata)
            return metadata

        except Exception as e:
            # Cleanup on failure
            delete_document_files(doc_id)
            raise e

    def get_document_status(self, document_id: str) -> Optional[Dict[str, Any]]:
        return get_document_metadata(document_id)

    def list_documents(self) -> List[Dict[str, Any]]:
        return list_all_metadata()

    def delete_document(self, document_id: str) -> bool:
        """Deletes vector embeddings, BM25 indices, metadata, and PDF file."""
        self.vector_service.delete_document_chunks(document_id)
        self.bm25_service.delete_document_chunks(document_id)
        return delete_document_files(document_id)
