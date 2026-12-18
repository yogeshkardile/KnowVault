
from app.services.vector_store import VectorStore
from app.services.retriever import retrieve_documents
from app.services.llm import generate_answer


# Step 1: Load FAISS database
vector_store = VectorStore.load("data/processed")

# Step 2: User question
query = "What is machine learning?"

# Step 3: Retrieve relevant chunks
retrieved_chunks = retrieve_documents(
    query=query,
    vector_store=vector_store,
    top_k=5
)

print("Retrieved chunks:", len(retrieved_chunks))

# Step 4: Generate answer
result = generate_answer(
    query=query,
    retrieved_chunks=retrieved_chunks
)

# Step 5: Display answer
print("\n========== KNOWVAULT ANSWER ==========")

print(result["answer"])

print("\n========== SOURCES ==========")

for source in result["sources"]:
    print(
        f'{source["reference"]}: '
        f'{source["source"]} '
        f'(Page {source["page"]})'
    )

print("\nModel:", result["model"])
