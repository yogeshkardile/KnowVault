from app.core.config import CHUNK_SIZE, CHUNK_OVERLAP

def create_chunks(
    pages: list[dict],
    chunk_size: int = CHUNK_SIZE,
    chunk_overlap: int = CHUNK_OVERLAP
) -> list[dict]:

    if chunk_size <= 0:
        raise ValueError("Chunk size must be greater than zero.")

    if chunk_overlap < 0:
        raise ValueError("Chunk overlap cannot be negative.")

    if chunk_overlap >= chunk_size:
        raise ValueError("Chunk overlap must be smaller than chunk size.")

    chunks = []
    for page_data in pages:
        text = page_data["text"].strip()
        if not text:
            continue

        metadata = page_data["metadata"]
        words = text.split()
        start = 0
        while start < len(words):
            end = start + chunk_size
            chunk_words = words[start:end]
            chunk_text = " ".join(chunk_words)
            chunks.append({
                "text": chunk_text,
                "metadata": {
                    **metadata,
                    "chunk_id": len(chunks),
                    "start_word": start,
                    "end_word": min(end, len(words))
                }
            })

            if end >= len(words):
                break
            start = end - chunk_overlap

    return chunks

"""
output format:

[
    {
        "text": "Machine learning uses data to learn patterns...",
        "metadata": {
            "source": "ml.pdf",
            "page": 1,
            "chunk_id": 0,
            "start_word": 0,
            "end_word": 500
        }
    }
]
"""
