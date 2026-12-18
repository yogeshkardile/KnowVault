from typing import Any
from app.core.config import TOP_K
from app.services.embeddings import encode_query
from app.services.vector_store import VectorStore

def retrieve_documents(
    query: str,
    vector_store: VectorStore,
    top_k: int | None = None,
    min_score: float | None = None,
) -> list[dict[str, Any]]:
    """Retrieve the most relevant document chunks for a given user query."""
    if not isinstance(query, str) or not query.strip():
        raise ValueError("Query must be a non-empty string.")

    if vector_store is None:
        raise ValueError("Vector store is required.")

    effective_top_k = TOP_K if top_k is None else top_k
    if effective_top_k <= 0:
        raise ValueError("top_k must be greater than zero.")

    query_embedding = encode_query(query)
    results = vector_store.search(query_embedding, top_k=effective_top_k)

    if min_score is not None:
        results = [item for item in results if item["score"] >= min_score]

    return results