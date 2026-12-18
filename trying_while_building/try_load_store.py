
from app.services.vector_store import VectorStore
from app.services.embeddings import encode_query

# Load previously saved database
vector_store = VectorStore.load("data/processed")

print("Loaded vectors:", vector_store.index.ntotal)

# Search without processing PDFs again
query = "Explain deep learning"

query_embedding = encode_query(query)

results = vector_store.search(
    query_embedding,
    top_k=3
)

for result in results:
    print("\nScore:", result["score"])
    print("Source:", result["metadata"]["source"])
    print("Page:", result["metadata"]["page"])
    print("Text:", result["text"][:200])
