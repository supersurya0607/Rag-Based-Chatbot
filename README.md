# 📄 Multilingual Multi-Document Hybrid RAG Q&A System

[![Python 3.12](https://img.shields.io/badge/Python-3.12-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110.0-009688.svg)](https://fastapi.tiangolo.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.32.0-FF4B4B.svg)](https://streamlit.io/)
[![ChromaDB](https://img.shields.io/badge/ChromaDB-VectorDB-orange.svg)](https://www.trychroma.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

A production-grade, strictly grounded **Multilingual Multi-Document Hybrid RAG (Retrieval-Augmented Generation)** Q&A system built using **FastAPI, Streamlit, PyMuPDF, Hugging Face Embeddings, ChromaDB, BM25, Groq API, Gemini API, and Security Guardrails**.

---

## 🌟 Key Features

- **Strictly Grounded Q&A**: Answers exclusively using evidence retrieved from user-uploaded PDFs. Explicitly refuses out-of-domain queries with *"The requested information is not available in the selected documents."*
- **Hybrid Retrieval Engine (Dense + Sparse)**: Combines dense vector search (`sentence-transformers/all-MiniLM-L6-v2`) with sparse keyword search (`BM25`) fused via **Reciprocal Rank Fusion (RRF)**.
- **Document Isolation Filter**: Restricts retrieval strictly to user-selected documents, preventing cross-document data leakage.
- **Automatic Multilingual Support**: Automatically detects input query languages (English, Tamil, Hindi, Spanish, French, German) and synthesizes grounded answers in the user's language.
- **Dual-LLM Resilience Layer**: Primary generation powered by **Groq API** (`groq/compound-mini`) with automatic fallback to **Google Gemini API** (`gemini-3.6-flash`) for 99.9% availability.
- **Security Guardrails**: Stage 1 input guardrails block prompt injection attempts (*"Ignore previous instructions"*); Stage 2 output guardrails prevent system prompt leakage.
- **Answerability & Grounding Evaluator**: Validates token overlap and dense similarity metrics to eliminate hallucinations before invoking LLMs.
- **Direct Drag & Drop Uploader**: Upload PDFs directly from the Chat landing page or the Document Management Dashboard.
- **Page-Level Citations & Evidence Viewer**: Every generated answer provides clickable citations displaying document filenames, page numbers, and exact context passages.
- **Multi-Document Comparison Mode**: Dedicated cross-document comparison page extracting comparative highlights and metrics.

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    subgraph UI ["Frontend (Streamlit)"]
        ChatPage["💬 Chat Page & Direct Uploader"]
        DocPage["📄 Document Dashboard"]
        ComparePage["⚖️ Multi-Doc Comparison"]
    end

    subgraph API ["Backend (FastAPI)"]
        Router["REST Router (/api/chat, /api/documents)"]
        Guard["🛡️ Security Guardrails"]
        Evaluator["🎯 Answerability Evaluator"]
        LLMService["🤖 LLM Engine (Groq -> Gemini Fallback)"]
    end

    subgraph Engine ["RAG Pipeline"]
        PDFExtract["PyMuPDF Text Extractor"]
        Chunker["Recursive Character Splitter"]
        Embedder["Hugging Face Dense Encoder"]
        Chroma["ChromaDB Vector Store"]
        BM25["BM25 Sparse Store"]
        RRF["Reciprocal Rank Fusion (RRF)"]
    end

    ChatPage --> Router
    DocPage --> Router
    ComparePage --> Router

    Router --> PDFExtract
    PDFExtract --> Chunker
    Chunker --> Embedder
    Chunker --> BM25
    Embedder --> Chroma

    Router --> Guard
    Guard --> RRF
    Chroma --> RRF
    BM25 --> RRF
    RRF --> Evaluator
    Evaluator --> LLMService
```

---

## 📁 Directory Structure

```text
multilingual-rag-chatbot/
│
├── backend/
│   ├── main.py                     # FastAPI server entry point
│   ├── config.py                   # Environment settings & Pydantic BaseSettings
│   ├── models/
│   │   ├── request_models.py       # Pydantic Request Schemas
│   │   └── response_models.py      # Pydantic Response Schemas
│   ├── routes/
│   │   ├── documents.py            # Upload, List, & Delete API endpoints
│   │   └── chat.py                 # Grounded RAG Chat & Comparison endpoints
│   ├── services/
│   │   ├── document_service.py     # High-level document lifecycle coordinator
│   │   ├── pdf_service.py          # PyMuPDF page-level extraction & validation
│   │   ├── chunking_service.py     # Paragraph/Sentence recursive text splitter
│   │   ├── embedding_service.py    # Batched Hugging Face dense embeddings
│   │   ├── vector_service.py       # ChromaDB vector collection singleton
│   │   ├── bm25_service.py         # In-memory BM25 sparse index singleton
│   │   ├── retrieval_service.py    # Hybrid RRF fusion retrieval engine
│   │   ├── answerability_service.py# Grounding thresholding & score evaluator
│   │   ├── language_service.py     # Automatic language detection (langdetect + Indic regex)
│   │   ├── llm_service.py          # Groq & Gemini provider fallback abstraction
│   │   ├── guardrail_service.py    # Security input injection & output leak guards
│   │   └── citation_service.py     # Citation builder & evidence strength calculator
│   └── utils/
│       ├── file_utils.py           # File operations & metadata storage
│       └── text_utils.py           # String tokenization & cleaning
│
├── frontend/
│   ├── app.py                      # Streamlit entrypoint & dark theme styling
│   ├── views/
│   │   ├── chat_view.py            # Chat interface & direct PDF uploader
│   │   ├── documents_view.py       # Document management dashboard
│   │   └── compare_view.py         # Cross-document comparison page
│   └── components/
│       ├── document_selector.py    # Sidebar document scope filter
│       ├── source_viewer.py        # Citation expander & evidence viewer
│       └── answer_renderer.py      # Structured response cards renderer
│
├── data/
│   ├── uploads/                    # PDF file storage
│   ├── chroma_db/                  # ChromaDB vector store directory
│   └── metadata/                   # JSON document metadata store
│
├── tests/
│   ├── test_upload.py              # PDF upload & validation tests
│   ├── test_extraction.py          # Text extraction & chunking tests
│   ├── test_retrieval.py           # Dense, BM25, & RRF hybrid search tests
│   ├── test_answerability.py       # Anti-hallucination evaluator tests
│   ├── test_multilingual.py        # Language detection tests
│   ├── test_guardrails.py          # Security guardrail tests
│   └── test_chat.py                # End-to-end RAG chat pipeline integration test
│
├── .env.example
├── requirements.txt
├── README.md
└── run.py                          # Single-command unified server launcher
```

---

## ⚡ Quick Start Guide

### 1. Clone Repository & Setup Virtual Environment

```bash
git clone https://github.com/JOEL352006/Multilingual-Multi-Document-Hybrid-RAG-System.git
cd Multilingual-Multi-Document-Hybrid-RAG-System

# Create virtual environment
python -m venv venv

# Activate environment (Windows):
venv\Scripts\activate

# Activate environment (Linux/macOS):
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment Variables

Create a `.env` file in the root directory (refer to `.env.example`):

```env
GROQ_API_KEY=gsk_your_groq_api_key
GEMINI_API_KEY=AQ_your_gemini_api_key

GROQ_MODEL=groq/compound-mini
GEMINI_MODEL=gemini-3.6-flash

CHROMA_PERSIST_DIR=./data/chroma_db
UPLOAD_DIR=./data/uploads
METADATA_DIR=./data/metadata

EMBEDDING_MODEL_NAME=sentence-transformers/all-MiniLM-L6-v2
CHUNK_SIZE=600
CHUNK_OVERLAP=100
HYBRID_TOP_K=5
ANSWERABILITY_THRESHOLD=0.20
```

### 3. Run the Application

Launch both the **FastAPI Backend** and **Streamlit Frontend** with a single command:

```bash
python run.py
```

- **Streamlit Web UI**: [`http://localhost:8501`](http://localhost:8501)
- **FastAPI API Docs (Swagger)**: [`http://localhost:8000/docs`](http://localhost:8000/docs)

---

## 🧪 Running Automated Tests

Run the complete 13-suite pytest suite:

```bash
python -m pytest -v
```

---

## 📡 REST API Reference

| Endpoint | Method | Description |
|---|---|---|
| `/api/documents/upload` | `POST` | Upload and index a new PDF document |
| `/api/documents` | `GET` | Retrieve list of all uploaded documents |
| `/api/documents/{id}` | `DELETE` | Delete PDF, vector embeddings, BM25 indices, and metadata |
| `/api/chat` | `POST` | Execute grounded RAG Q&A or multi-document comparison |
| `/` | `GET` | API Health Check |

### Sample Chat Request (`POST /api/chat`)

```json
{
  "query": "What are the key financial risks outlined in the report?",
  "document_ids": ["9f8c12a4-5678-4321-9abc-def012345678"],
  "language": "auto",
  "mode": "chat"
}
```

### Sample Chat Response

```json
{
  "answerable": true,
  "language": "en",
  "answer": "The primary financial risks identified include market volatility and liquidity risk.",
  "key_points": [
    "Market volatility impacted foreign currency exchange reserves.",
    "Liquidity buffers were increased by 15% to mitigate short-term debt obligations."
  ],
  "sources": [
    {
      "document": "annual_report.pdf",
      "page": 12,
      "chunk_id": "9f8c12a4_p12_c1",
      "snippet": "Market volatility impacted foreign currency exchange reserves..."
    }
  ],
  "evidence_strength": "high"
}
```

---

## 📜 License

This project is open-source and available under the [MIT License](LICENSE).
