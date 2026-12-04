from io import BytesIO
from pypdf import PdfReader

def extract_pages(data: bytes) -> list[dict]:
    reader=PdfReader(BytesIO(data))
    return [{'page':i,'text':(p.extract_text() or '').strip()} for i,p in enumerate(reader.pages,1) if (p.extract_text() or '').strip()]

def chunk_pages(pages: list[dict], chunk_words: int=350, overlap: int=60) -> list[dict]:
    chunks=[]
    for page in pages:
        words=page['text'].split(); start=0
        while start<len(words):
            text=' '.join(words[start:start+chunk_words]).strip()
            if text: chunks.append({'text':text,'page':page['page']})
            start+=max(1,chunk_words-overlap)
    return chunks
