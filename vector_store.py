"""
Wraps ChromaDB (local vector database) + sentence-transformers embeddings.
This is the retrieval half of RAG: store document chunks as vectors,
then retrieve the most relevant ones for a given question.
"""
import chromadb
from sentence_transformers import SentenceTransformer

# Small, fast, free, runs on CPU - good for a student project / demo
EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"

model = SentenceTransformer(EMBEDDING_MODEL_NAME)
client = chromadb.PersistentClient(path="./chroma_data")


def get_or_create_collection(doc_id: str):
    return client.get_or_create_collection(name=f"doc_{doc_id}")


def embed_texts(texts: list[str]) -> list[list[float]]:
    return model.encode(texts, show_progress_bar=False).tolist()


def store_chunks(doc_id: str, chunks: list[str]):
    collection = get_or_create_collection(doc_id)
    embeddings = embed_texts(chunks)
    ids = [f"{doc_id}_{i}" for i in range(len(chunks))]
    collection.add(
        embeddings=embeddings,
        documents=chunks,
        ids=ids,
    )


def retrieve_relevant_chunks(doc_id: str, question: str, top_k: int = 4) -> list[str]:
    collection = get_or_create_collection(doc_id)
    question_embedding = embed_texts([question])[0]
    results = collection.query(
        query_embeddings=[question_embedding],
        n_results=top_k,
    )
    return results["documents"][0] if results["documents"] else []
