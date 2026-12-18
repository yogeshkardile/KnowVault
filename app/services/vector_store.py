import json
from pathlib import Path
import faiss
import numpy as np

class VectorStore:
    """In-memory FAISS cosine/inner-product index with aligned JSON metadata."""
    def __init__(self, dimension: int = 384) -> None:
        if dimension <= 0:
            raise ValueError("dimension must be greater than zero.")
        self.dimension = dimension
        self.index = faiss.IndexFlatIP(dimension)
        self.metadata: list[dict] = []

    def add(self, embeddings: np.ndarray, chunks: list[dict]) -> None:
        vectors = np.asarray(embeddings, dtype=np.float32)

        if vectors.ndim != 2:
            raise ValueError("Embeddings must be a 2D array.")
        if vectors.shape[1] != self.dimension:
            raise ValueError("Embedding dimension mismatch.")
        if len(vectors) != len(chunks):
            raise ValueError("Embeddings and chunks count mismatch.")
        if len(vectors) == 0:
            return
        if not np.isfinite(vectors).all():
            raise ValueError("Embeddings contain invalid values.")

        norms = np.linalg.norm(vectors, axis=1)
        if not np.allclose(norms, 1.0, atol=1e-4):
            raise ValueError("Embeddings must be normalized.")

        vectors = np.ascontiguousarray(embeddings, dtype=np.float32)
        self.index.add(vectors)
        self.metadata.extend(chunks)

    def search(self, query_embedding: np.ndarray, top_k: int = 5) -> list[dict]:
        query = np.asarray(query_embedding, dtype=np.float32)

        if query.ndim == 1:
            query = query.reshape(1, -1)
        if query.shape != (1, self.dimension):
            raise ValueError("Invalid query embedding shape.")
        if not np.isfinite(query).all():
            raise ValueError("Query embedding contains invalid values.")
        if not np.isclose(np.linalg.norm(query), 1.0, atol=1e-4):
            raise ValueError("Query embedding must be normalized.")
        if top_k <= 0:
            raise ValueError("top_k must be greater than zero.")
        if self.index.ntotal == 0:
            return []

        k = min(top_k, self.index.ntotal)
        scores = np.empty((1, k), dtype=np.float32)
        indices = np.empty((1, k), dtype=np.int64)
        scores, indices = self.index.search(query, k)

        results: list[dict] = []
        for score, idx in zip(scores[0], indices[0]):
            if idx == -1:
                continue
            item = self.metadata[idx]
            results.append({
                "score": float(score),
                "text": item["text"],
                "metadata": item["metadata"],
            })
        return results

    def save(self, directory: str | Path) -> None:
        store_dir = Path(directory)
        store_dir.mkdir(parents=True, exist_ok=True)

        faiss.write_index(self.index, str(store_dir / "index.faiss"))

        tmp_metadata = store_dir / "metadata.json.tmp"
        final_metadata = store_dir / "metadata.json"
        with open(tmp_metadata, "w", encoding="utf-8") as file:
            json.dump(self.metadata, file, ensure_ascii=False, indent=4)
        tmp_metadata.replace(final_metadata)

    @classmethod
    def load(cls, directory: str | Path) -> "VectorStore":
        store_dir = Path(directory)
        index_path = store_dir / "index.faiss"
        metadata_path = store_dir / "metadata.json"

        if not index_path.exists() or not metadata_path.exists():
            raise FileNotFoundError("Vector store files not found.")

        index = faiss.read_index(str(index_path))
        with open(metadata_path, "r", encoding="utf-8") as file:
            metadata = json.load(file)

        if index.d <= 0:
            raise ValueError("Invalid index dimension.")
        if not isinstance(metadata, list) or index.ntotal != len(metadata):
            raise ValueError("Index and metadata are inconsistent.")

        store = cls(dimension=index.d)
        store.index = index
        store.metadata = metadata
        return store