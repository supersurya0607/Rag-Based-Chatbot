import os
import json
import uuid
from typing import Dict, Any, List
from backend.config import settings

def generate_uuid() -> str:
    return str(uuid.uuid4())

def save_uploaded_file(file_bytes: bytes, filename: str) -> tuple[str, str]:
    """Saves file to disk with a unique ID and returns (document_id, filepath)."""
    document_id = generate_uuid()
    safe_filename = f"{document_id}_{filename}"
    filepath = os.path.join(settings.UPLOAD_DIR, safe_filename)
    with open(filepath, "wb") as f:
        f.write(file_bytes)
    return document_id, filepath

def save_document_metadata(document_id: str, metadata: Dict[str, Any]) -> str:
    filepath = os.path.join(settings.METADATA_DIR, f"{document_id}.json")
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)
    return filepath

def get_document_metadata(document_id: str) -> Dict[str, Any] | None:
    filepath = os.path.join(settings.METADATA_DIR, f"{document_id}.json")
    if not os.path.exists(filepath):
        return None
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, dict) else None
    except Exception:
        return None

def list_all_metadata() -> List[Dict[str, Any]]:
    docs = []
    if not os.path.exists(settings.METADATA_DIR):
        return docs
    for filename in os.listdir(settings.METADATA_DIR):
        if filename.endswith(".json") and filename != "bm25_store.json":
            filepath = os.path.join(settings.METADATA_DIR, filename)
            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, dict) and "document_id" in data:
                        docs.append(data)
            except Exception:
                continue
    return docs

def delete_document_files(document_id: str) -> bool:
    meta = get_document_metadata(document_id)
    if meta:
        filepath = meta.get("filepath")
        if filepath and os.path.exists(filepath):
            try:
                os.remove(filepath)
            except Exception:
                pass
    meta_filepath = os.path.join(settings.METADATA_DIR, f"{document_id}.json")
    if os.path.exists(meta_filepath):
        try:
            os.remove(meta_filepath)
        except Exception:
            pass
    return True
