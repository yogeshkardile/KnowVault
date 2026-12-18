
from app.services.pdf_loader import extract_text_from_pdf
from app.services.chunking import create_chunks
from app.services.embeddings import encode_texts, encode_query

# Step 1: Extract PDF content
pages = extract_text_from_pdf(
    "data/uploads/dvp.pdf"
)

# Step 2: Create chunks
chunks = create_chunks(pages)

# Step 3: Extract chunk text
texts = [chunk["text"] for chunk in chunks]

# Step 4: Generate embeddings
embeddings = encode_texts(texts)

print("Total chunks:", len(chunks))
print("Embedding shape:", embeddings.shape)
print("Embedding dimension:", embeddings.shape[1])

# Step 5: Generate query embedding
query = "What is machine learning?"

query_embedding = encode_query(query)

print("Query embedding shape:", query_embedding.shape)
