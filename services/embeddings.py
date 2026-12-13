
import threading
import numpy as np

MODEL = None
LOCK = threading.Lock()
CACHE = {}


def embeddings(texts):
    global MODEL

    with LOCK:
        if MODEL is None:
            from fastembed import TextEmbedding

            MODEL = TextEmbedding(
                model_name="sentence-transformers/all-MiniLM-L6-v2",
                threads=1
            )

        if len(CACHE) > 1000:
            CACHE.clear()

        missing = list(
            dict.fromkeys(t for t in texts if t not in CACHE)
        )

        if missing:
            vectors = MODEL.embed(missing, batch_size=4)

            for text, vector in zip(missing, vectors):
                vector = np.asarray(vector, dtype=np.float32)
                norm = np.linalg.norm(vector)
                CACHE[text] = vector / max(norm, 1e-12)

        return [CACHE[t] for t in texts]
