import hashlib
import os
import re

import chromadb

from .config import CHROMA_DIR

DIMENSIONS = 384
TOKEN_RE = re.compile(r"[a-z0-9]+")

os.makedirs(CHROMA_DIR, exist_ok=True)
client = chromadb.PersistentClient(path=CHROMA_DIR)


def embed_text(text: str) -> list[float]:
    """Create deterministic, lightweight hashed unigram/bigram vectors."""
    tokens = TOKEN_RE.findall(text.lower())
    vector = [0.0] * DIMENSIONS
    features = tokens + [f"{tokens[i]}_{tokens[i + 1]}" for i in range(len(tokens) - 1)]

    for feature in features:
        digest = hashlib.blake2b(feature.encode("utf-8"), digest_size=8).digest()
        value = int.from_bytes(digest[:4], "little")
        index = value % DIMENSIONS
        sign = 1.0 if digest[4] & 1 else -1.0
        vector[index] += sign

    norm = sum(value * value for value in vector) ** 0.5
    if norm:
        vector = [value / norm for value in vector]
    return vector


def collection_for(doc_id):
    return client.get_or_create_collection(name="doc_" + doc_id)


def add_chunks(doc_id, chunks):
    if not chunks:
        raise ValueError("No readable text found in this PDF.")
    col = collection_for(doc_id)
    texts = [item["text"] for item in chunks]
    embeddings = [embed_text(text) for text in texts]
    col.add(
        ids=[f"{doc_id}_{index}" for index in range(len(chunks))],
        documents=texts,
        embeddings=embeddings,
        metadatas=[{"page": item["page"]} for item in chunks],
    )


def retrieve(doc_ids, question, top_k=5):
    embedding = embed_text(question)
    found = []
    for doc_id in doc_ids:
        try:
            result = collection_for(doc_id).query(
                query_embeddings=[embedding],
                n_results=top_k,
            )
            documents = (result.get("documents") or [[]])[0]
            metadatas = (result.get("metadatas") or [[]])[0]
            distances = (result.get("distances") or [[]])[0]
            for text, metadata, distance in zip(documents, metadatas, distances):
                found.append({
                    "text": text,
                    "page": metadata.get("page"),
                    "doc_id": doc_id,
                    "distance": distance,
                })
        except Exception:
            continue
    return sorted(found, key=lambda item: item["distance"])[:top_k]
