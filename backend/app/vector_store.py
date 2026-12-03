import os
import chromadb
from sentence_transformers import SentenceTransformer
from .config import CHROMA_DIR
os.makedirs(CHROMA_DIR,exist_ok=True)
client=chromadb.PersistentClient(path=CHROMA_DIR)
model=SentenceTransformer('all-MiniLM-L6-v2')

def collection_for(doc_id): return client.get_or_create_collection(name='doc_'+doc_id)
def add_chunks(doc_id,chunks):
    if not chunks: raise ValueError('No readable text found in this PDF.')
    col=collection_for(doc_id); texts=[x['text'] for x in chunks]
    embeddings=model.encode(texts,show_progress_bar=False).tolist()
    col.add(ids=[f'{doc_id}_{i}' for i in range(len(chunks))],documents=texts,embeddings=embeddings,metadatas=[{'page':x['page']} for x in chunks])
def retrieve(doc_ids,question,top_k=5):
    emb=model.encode([question],show_progress_bar=False).tolist()[0]; found=[]
    for doc_id in doc_ids:
        try:
            res=collection_for(doc_id).query(query_embeddings=[emb],n_results=top_k)
            docs=(res.get('documents') or [[]])[0]; metas=(res.get('metadatas') or [[]])[0]; distances=(res.get('distances') or [[]])[0]
            for text,meta,distance in zip(docs,metas,distances): found.append({'text':text,'page':meta.get('page'),'doc_id':doc_id,'distance':distance})
        except Exception: pass
    return sorted(found,key=lambda x:x['distance'])[:top_k]
