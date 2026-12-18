from threading import Lock
import numpy as np
from sentence_transformers import SentenceTransformer
from app.core.config import EMBEDDING_MODEL

_model: SentenceTransformer | None = None
_model_lock = Lock()

def get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        with _model_lock:
            if _model is None:
                _model = SentenceTransformer(EMBEDDING_MODEL, device="cpu")
    return _model


def encode_texts(
    texts: list[str],
    batch_size: int = 32,
    show_progress_bar: bool = False,
) -> np.ndarray:
    """Convert multiple document texts into L2-normalized float32 embeddings."""
    if not texts:
        dim = get_model().get_sentence_embedding_dimension() or 384
        return np.empty((0, dim), dtype=np.float32)

    if not all(isinstance(text, str) and text.strip() for text in texts):
        raise ValueError("All texts must be non-empty strings.")

    model = get_model()
    embeddings = model.encode(
        texts,
        batch_size=batch_size,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=show_progress_bar,
    )
    return np.asarray(embeddings, dtype=np.float32)


def encode_query(query: str) -> np.ndarray:
    """Convert a user question into an L2-normalized float32 embedding."""
    if not isinstance(query, str) or not query.strip():
        raise ValueError("Query cannot be empty.")

    model = get_model()
    embedding = model.encode(
        query,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=False,
    )
    return np.asarray(embedding, dtype=np.float32)