"""
AI Study Buddy - FastAPI backend.

Endpoints:
  POST /upload        -> upload a PDF, extract + chunk + embed + store
  POST /ask            -> ask a question about a previously uploaded doc
  GET  /health         -> health check
"""
import uuid
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.pdf_processor import extract_text_from_pdf, chunk_text
from app.vector_store import store_chunks, retrieve_relevant_chunks
from app.generator import generate_answer

app = FastAPI(title="AI Study Buddy API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten this to your frontend domain in production
    allow_methods=["*"],
    allow_headers=["*"],
)


class AskRequest(BaseModel):
    doc_id: str
    question: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    file_bytes = await file.read()
    text = extract_text_from_pdf(file_bytes)

    if not text.strip():
        raise HTTPException(
            status_code=400,
            detail="Could not extract text from this PDF (it may be a scanned image).",
        )

    chunks = chunk_text(text)
    doc_id = str(uuid.uuid4())
    store_chunks(doc_id, chunks)

    return {
        "doc_id": doc_id,
        "filename": file.filename,
        "num_chunks": len(chunks),
    }


@app.post("/ask")
def ask_question(payload: AskRequest):
    relevant_chunks = retrieve_relevant_chunks(payload.doc_id, payload.question)
    answer = generate_answer(payload.question, relevant_chunks)
    return {
        "answer": answer,
        "sources": relevant_chunks,
    }
