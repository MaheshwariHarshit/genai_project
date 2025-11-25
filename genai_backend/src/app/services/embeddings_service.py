# FILE: src/app/services/embeddings_service.py
import os, numpy as np
from app.core.config import settings
try:
    if settings.USE_FAISS:
        import faiss
        FAISS_AVAILABLE = True
    else:
        FAISS_AVAILABLE = False
except Exception:
    FAISS_AVAILABLE = False

class InMemoryStore:
    def __init__(self):
        self.data = []  # list of (id, vec, meta)
    def add(self, id, vec, meta):
        self.data.append((id, np.array(vec), meta))
    def search(self, qvec, topk=5):
        if not self.data: return []
        sims = []
        for id,vec,meta in self.data:
            sim = float(np.dot(qvec, vec) / (np.linalg.norm(qvec)*np.linalg.norm(vec) + 1e-9))
            sims.append((id, sim, meta))
        sims.sort(key=lambda x: x[1], reverse=True)
        return sims[:topk]

store = InMemoryStore()

def get_embedding(text):
    # placeholder deterministic pseudo-embedding
    np.random.seed(abs(hash(text)) % (2**32))
    return np.random.rand(512).tolist()

def index_feedback_items(items):
    for i,item in enumerate(items):
        txt = item.get('comment') or item.get('text') or ''
        vec = get_embedding(txt)
        store.add(item.get('id', str(i)), vec, {'source': item.get('source')})

def semantic_search(query, topk=5):
    q = get_embedding(query)
    return store.search(q, topk)
