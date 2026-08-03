"""
Handles PDF text extraction and chunking.
Chunking strategy: overlapping fixed-size chunks so context isn't
cut off mid-sentence at chunk boundaries.
"""
from pypdf import PdfReader
import io


def extract_text_from_pdf(file_bytes: bytes) -> str:
    reader = PdfReader(io.BytesIO(file_bytes))
    full_text = []
    for page_num, page in enumerate(reader.pages):
        text = page.extract_text() or ""
        full_text.append(text)
    return "\n".join(full_text)


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> list[str]:
    """
    Splits text into overlapping word-based chunks.
    chunk_size and overlap are measured in words, not characters,
    which keeps chunks more semantically coherent.
    """
    words = text.split()
    if not words:
        return []

    chunks = []
    start = 0
    while start < len(words):
        end = start + chunk_size
        chunk = " ".join(words[start:end])
        chunks.append(chunk)
        start += chunk_size - overlap  # move forward with overlap

    return chunks
