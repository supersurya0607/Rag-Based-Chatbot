import fitz  # PyMuPDF
from typing import List, Dict, Any
from backend.utils.text_utils import clean_text

class PDFService:
    @staticmethod
    def extract_pages(file_bytes: bytes, filename: str) -> List[Dict[str, Any]]:
        """
        Extracts text per page from PDF bytes using PyMuPDF (fitz).
        Validates PDF structure and rejects unreadable or corrupted files.
        """
        try:
            doc = fitz.open(stream=file_bytes, filetype="pdf")
        except Exception as e:
            raise ValueError(f"Invalid or corrupted PDF file '{filename}': {str(e)}")
            
        if doc.is_encrypted:
            raise ValueError(f"PDF file '{filename}' is password protected / encrypted.")

        pages_data = []
        for page_index in range(len(doc)):
            page = doc.load_page(page_index)
            text = page.get_text("text")
            cleaned = clean_text(text)
            pages_data.append({
                "page": page_index + 1,  # 1-indexed page numbering
                "text": cleaned,
                "raw_text": text
            })

        doc.close()

        if not pages_data or all(len(p["text"]) == 0 for p in pages_data):
            raise ValueError(f"PDF file '{filename}' contains no extractable text.")

        return pages_data
