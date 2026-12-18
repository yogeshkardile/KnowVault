
from app.services.vector_store import VectorStore
from app.services.retriever import retrieve_documents


# Step 1: Load previously saved FAISS database
vector_store = VectorStore.load("data/processed")

print("Total vectors:", vector_store.index.ntotal)


# Step 2: Ask a question
query = "What is machine learning?"


# Step 3: Retrieve relevant documents
results = retrieve_documents(
    query=query,
    vector_store=vector_store,
    top_k=5
)


# Step 4: Display results
print("\nQuery:", query)
print("\nRetrieved documents:", len(results))

for i, result in enumerate(results, start=1):

    print(f"\n{'=' * 50}")
    print(f"Result {i}")

    print("Similarity:", result["score"])
    print("Source:", result["metadata"]["source"])
    print("Page:", result["metadata"]["page"])
    print("Chunk ID:", result["metadata"]["chunk_id"])

    print("\nContent:")
    print(result["text"][:300])
