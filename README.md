# 📚 AI Study Buddy — RAG-based PDF Q&A App

Upload a PDF (lecture notes, textbook chapter, research paper) and ask questions about it.
Answers are **grounded in the actual document** using Retrieval-Augmented Generation (RAG) —
not a generic LLM guess.

## How it works (RAG pipeline)

1. **Upload & Extract** — PDF text is extracted with `pypdf`.
2. **Chunk** — Text is split into overlapping ~500-word chunks so context isn't lost at boundaries.
3. **Embed** — Each chunk is converted into a vector using `sentence-transformers` (`all-MiniLM-L6-v2`).
4. **Store** — Vectors are stored in `ChromaDB`, a local vector database.
5. **Retrieve** — When you ask a question, it's embedded too, and the most similar chunks
   (cosine similarity) are pulled from ChromaDB.
6. **Generate** — The retrieved chunks + your question are sent to an LLM (Groq's free
   Llama 3.1 API) with instructions to answer *only* from that context.

This means answers are traceable back to the source document — you can see exactly
which chunks were used (shown in the UI under "Sources used").

## Tech Stack

- **Frontend:** React + Vite
- **Backend:** FastAPI (Python)
- **Vector DB:** ChromaDB
- **Embeddings:** sentence-transformers (all-MiniLM-L6-v2)
- **LLM:** Groq (Llama 3.1 8B, free tier)
- **PDF parsing:** pypdf

## Running locally

### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env       # add your free Groq API key
uvicorn app.main:app --reload
```
Backend runs at `http://localhost:8000`

### Frontend
```bash
cd frontend
npm install
npm run dev
```
Frontend runs at `http://localhost:5173`

## Deployment (free tier)

- **Backend:** Deploy `backend/` to [Render](https://render.com) as a Docker web service (uses the included `Dockerfile`). Add `GROQ_API_KEY` as an environment variable.
- **Frontend:** Deploy `frontend/` to [Vercel](https://vercel.com). Set `VITE_API_URL` to your Render backend URL.

## Why this architecture (interview talking points)

- **Why RAG instead of just asking an LLM directly?** LLMs hallucinate and don't know your
  specific document. RAG grounds answers in retrieved, real content — more accurate and traceable.
- **Why chunk with overlap?** Prevents relevant context from being split awkwardly across
  chunk boundaries, which would hurt retrieval quality.
- **Why a separate embedding model instead of using the LLM for retrieval too?** Embedding
  models are much cheaper/faster for similarity search; using an LLM for retrieval would be
  slow and expensive at scale.
- **Why ChromaDB?** Lightweight, runs locally with no external service needed — good for a
  student project, but the same code pattern scales to Pinecone/Weaviate in production.

## Possible extensions
- Multi-document support (ask across several PDFs at once)
- User auth + saved chat history (could reuse MERN auth patterns here)
- Streaming responses (token-by-token) instead of waiting for the full answer
- Support for scanned PDFs via OCR (Tesseract)
