# StudyMate AI — personalized learning platform

StudyMate AI turns lecture notes and textbooks into a grounded study assistant. This repository upgrade organizes the original FastAPI + React + ChromaDB + Sentence Transformers + Groq project into a runnable monorepo.

## Implemented
- Upload multiple text-based PDFs and query across all uploaded documents.
- Page-aware extraction and overlapping text chunks.
- Sentence Transformers embeddings with ChromaDB vector retrieval.
- Groq LLM answers grounded in retrieved context, with document/page references.
- AI-generated multiple-choice quizzes and answer evaluation endpoints.
- Responsive React interface for document upload, chat, and quizzes.
- Health endpoint, configurable CORS, upload size validation, and environment-based secrets.

Scanned PDFs need OCR. Current retrieval is dense-vector only; hybrid BM25/reranking, login, progress analytics, and agent orchestration are not yet implemented.

## Layout
- backend/app: FastAPI routes, PDF processing, vector search, and LLM client.
- frontend/src: React application and styles.

## Run locally (Windows PowerShell)

Backend:
```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
# Add your Groq key to backend/.env
uvicorn app.main:app --reload --port 8000
```

Frontend (new terminal):
```powershell
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. API docs: http://localhost:8000/docs.

## Environment
Copy backend/.env.example to backend/.env. Configure GROQ_API_KEY, GROQ_MODEL, DATA_DIR, MAX_FILE_MB, and ALLOWED_ORIGINS. Never commit real secrets. Frontend may set VITE_API_URL in frontend/.env.local.

## API
- GET /health
- POST /documents/upload (multipart field: file)
- POST /chat/ask (JSON: doc_ids, question)
- POST /quiz/generate (JSON: doc_ids, count, difficulty)
- POST /quiz/evaluate (JSON: question, expected_answer, student_answer)

## Deployment
Deploy backend from the backend directory with build command `pip install -r requirements.txt` and start command `uvicorn app.main:app --host 0.0.0.0 --port $PORT`. Configure persistent disk for DATA_DIR (Chroma index), GROQ_API_KEY, and ALLOWED_ORIGINS. Deploy frontend from frontend with `npm run build`, output directory `dist`, and VITE_API_URL set to the backend URL.

## Production hardening
This is a single-user starter. Before multi-user production, add authentication, per-user document ownership, durable document metadata, rate limiting, background ingestion, managed vector storage, and stricter exception logging. Chroma uses local persistent storage and the embedding model loads in-process.
