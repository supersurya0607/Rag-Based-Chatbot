import uvicorn
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from backend.routes.documents import router as documents_router
from backend.routes.chat import router as chat_router
from backend.config import settings

app = FastAPI(
    title="Multilingual Multi-Document Hybrid RAG API",
    description="Production-grade grounded RAG Q&A system with FastAPI, PyMuPDF, ChromaDB, BM25, and LLM Guardrails.",
    version="1.0.0"
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global Exception Handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"detail": f"An unexpected server error occurred: {str(exc)}"}
    )

# Include API Routers
app.include_router(documents_router)
app.include_router(chat_router)

@app.get("/", tags=["Health Check"])
async def root():
    return {
        "status": "online",
        "service": "Multilingual Multi-Document Hybrid RAG API",
        "version": "1.0.0",
        "docs_url": "/docs"
    }

if __name__ == "__main__":
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)
