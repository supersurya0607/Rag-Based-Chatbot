from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

class SourceCitation(BaseModel):
    document: str = Field(..., description="Filename of supporting document")
    page: int = Field(..., description="Page number where evidence appears")
    chunk_id: str = Field(..., description="Unique chunk identifier")
    snippet: Optional[str] = Field(None, description="Extract snippet text for evidence display")

class ChatResponse(BaseModel):
    answerable: bool = Field(..., description="Whether question can be answered from selected docs")
    language: str = Field(..., description="Detected or requested ISO language code")
    answer: str = Field(..., description="Strictly grounded answer text")
    key_points: List[str] = Field(default_factory=list, description="Bullet key findings")
    sources: List[SourceCitation] = Field(default_factory=list, description="Page-level source citations")
    evidence_strength: str = Field("low", description="Evidence quality rating: high, medium, low, or none")

class DocumentInfo(BaseModel):
    document_id: str
    filename: str
    file_size: int
    upload_timestamp: str
    total_pages: int
    total_chunks: int
    status: str

class DocumentListResponse(BaseModel):
    documents: List[DocumentInfo]

class UploadResponse(BaseModel):
    document_id: str
    filename: str
    status: str
    message: str
    metadata: Optional[DocumentInfo] = None

class StatusResponse(BaseModel):
    document_id: str
    status: str
    metadata: Optional[DocumentInfo] = None
    error: Optional[str] = None

class DocumentComparisonItem(BaseModel):
    document_id: str
    filename: str
    key_findings: List[str]
    pages_cited: List[int]
    evidence_snippet: str

class ComparisonResponse(BaseModel):
    query: str
    language: str
    compared_documents: List[DocumentComparisonItem]
    synthesis: str
    key_differences: List[str]
