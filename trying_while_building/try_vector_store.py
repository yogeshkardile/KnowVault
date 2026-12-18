
from app.services.pdf_loader import extract_text_from_pdf
from app.services.chunking import create_chunks
from app.services.embeddings import encode_texts, encode_query
from app.services.vector_store import VectorStore


# 1. Extract PDF content
pages = extract_text_from_pdf(
    "data/uploads/dvp.pdf"
)

# 2. Create chunks
chunks = create_chunks(pages)

# 3. Generate embeddings
texts = [chunk["text"] for chunk in chunks]

embeddings = encode_texts(texts)

# 4. Initialize FAISS
vector_store = VectorStore(dimension=384)

# 5. Store vectors and metadata
vector_store.add(embeddings, chunks)

print("Total vectors stored:", vector_store.index.ntotal)

# 6. Search using a user question
query = "What is machine learning?"

query_embedding = encode_query(query)

results = vector_store.search(
    query_embedding,
    top_k=5
)

# 7. Display results
for i, result in enumerate(results, start=1):

    print(f"\nResult {i}")
    print("Similarity:", result["score"])
    print("Source:", result["metadata"]["source"])
    print("Page:", result["metadata"]["page"])
    print("Text:", result["text"][:300])

# 8. Save the vector database
vector_store.save("data/processed")

print("\nVector database saved successfully!")
