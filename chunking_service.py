import uuid
from typing import List, Dict, Any
from backend.config import settings
from backend.utils.text_utils import estimate_tokens

class ChunkingService:
    def __init__(self, chunk_size: int = None, chunk_overlap: int = None):
        # chunk_size in characters (~4 chars per token, so 600 tokens ≈ 2400 chars)
        self.chunk_token_size = chunk_size or settings.CHUNK_SIZE
        self.chunk_token_overlap = chunk_overlap or settings.CHUNK_OVERLAP
        self.max_chars = self.chunk_token_size * 4
        self.overlap_chars = self.chunk_token_overlap * 4

    def split_pages(
        self, document_id: str, filename: str, pages_data: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Splits page text recursively using sentence/paragraph boundaries while preserving metadata.
        Returns chunks matching the metadata schema.
        """
        chunks = []
        
        for page_info in pages_data:
            page_num = page_info["page"]
            text = page_info["text"]
            
            if not text:
                continue

            page_chunks = self._recursive_split(text, self.max_chars, self.overlap_chars)
            
            for idx, chunk_text in enumerate(page_chunks):
                chunk_id = f"{document_id}_p{page_num}_c{idx + 1}"
                chunks.append({
                    "document_id": document_id,
                    "filename": filename,
                    "page": page_num,
                    "chunk_id": chunk_id,
                    "text": chunk_text
                })

        return chunks

    def _recursive_split(self, text: str, max_chars: int, overlap_chars: int) -> List[str]:
        if len(text) <= max_chars:
            return [text] if text.strip() else []

        separators = ["\n\n", "\n", ". ", "? ", "! ", " ", ""]
        chosen_sep = ""
        for sep in separators:
            if sep in text:
                chosen_sep = sep
                break

        if not chosen_sep:
            # Fallback character split
            return [text[i:i + max_chars] for i in range(0, len(text), max_chars - overlap_chars)]

        splits = text.split(chosen_sep)
        chunks = []
        current_chunk = []
        current_length = 0

        for split in splits:
            split_len = len(split) + len(chosen_sep)
            if current_length + split_len > max_chars and current_chunk:
                joined = chosen_sep.join(current_chunk).strip()
                if joined:
                    chunks.append(joined)
                
                # Maintain overlap
                overlap_acc = []
                acc_len = 0
                for item in reversed(current_chunk):
                    if acc_len + len(item) <= overlap_chars:
                        overlap_acc.insert(0, item)
                        acc_len += len(item)
                    else:
                        break
                current_chunk = overlap_acc
                current_length = acc_len

            current_chunk.append(split)
            current_length += split_len

        if current_chunk:
            joined = chosen_sep.join(current_chunk).strip()
            if joined:
                chunks.append(joined)

        return chunks
