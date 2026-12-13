import threading
MODEL=None; LOCK=threading.Lock(); CACHE={}
def embeddings(texts):
    global MODEL
    with LOCK:
        if MODEL is None:
            from sentence_transformers import SentenceTransformer
            MODEL=SentenceTransformer('all-MiniLM-L6-v2')
        missing=list(dict.fromkeys(t for t in texts if t not in CACHE))
        if missing:
            for t,v in zip(missing,MODEL.encode(missing,normalize_embeddings=True)): CACHE[t]=v
        return [CACHE[t] for t in texts]
