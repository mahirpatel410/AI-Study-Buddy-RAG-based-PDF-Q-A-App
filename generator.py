"""
Generation half of RAG: takes retrieved chunks + the user's question,
builds a grounded prompt, and calls an LLM to produce an answer.

Uses Groq's free-tier API (fast, free, OpenAI-compatible) so this
project doesn't require a paid OpenAI key. If GROQ_API_KEY isn't set,
falls back to a simple extractive answer so the app still works offline/demo.
"""
import os
import requests

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL = "llama-3.1-8b-instant"


def build_prompt(question: str, context_chunks: list[str]) -> str:
    context = "\n\n---\n\n".join(context_chunks)
    return f"""You are a study assistant. Answer the question using ONLY the context below.
If the answer isn't in the context, say "I couldn't find that in the document."
Keep the answer concise and cite which part of the context you used.

Context:
{context}

Question: {question}

Answer:"""


def generate_answer(question: str, context_chunks: list[str]) -> str:
    if not context_chunks:
        return "I couldn't find any relevant content in the document for that question."

    prompt = build_prompt(question, context_chunks)

    if not GROQ_API_KEY:
        # Fallback: no LLM key configured, return the most relevant chunk directly
        return (
            "[No LLM key configured - showing most relevant excerpt instead]\n\n"
            + context_chunks[0]
        )

    response = requests.post(
        GROQ_URL,
        headers={"Authorization": f"Bearer {GROQ_API_KEY}"},
        json={
            "model": GROQ_MODEL,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.2,
            "max_tokens": 400,
        },
        timeout=30,
    )
    response.raise_for_status()
    data = response.json()
    return data["choices"][0]["message"]["content"]
