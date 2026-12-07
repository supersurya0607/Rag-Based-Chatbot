import os
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent

class Settings(BaseSettings):
    GROQ_API_KEY: str = ""
    GEMINI_API_KEY: str = ""
    
    GROQ_MODEL: str = "groq/compound-mini"
    GEMINI_MODEL: str = "gemini-3.6-flash"
    
    CHROMA_PERSIST_DIR: str = str(BASE_DIR / "data" / "chroma_db")
    UPLOAD_DIR: str = str(BASE_DIR / "data" / "uploads")
    METADATA_DIR: str = str(BASE_DIR / "data" / "metadata")
    
    EMBEDDING_MODEL_NAME: str = "sentence-transformers/paraphrase-multilingual-mpnet-base-v2"
    CHUNK_SIZE: int = 600
    CHUNK_OVERLAP: int = 100
    HYBRID_TOP_K: int = 5
    ANSWERABILITY_THRESHOLD: float = 0.20

    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings()

os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
os.makedirs(settings.CHROMA_PERSIST_DIR, exist_ok=True)
os.makedirs(settings.METADATA_DIR, exist_ok=True)
