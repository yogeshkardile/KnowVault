from app.services.pdf_loader import extract_text_from_pdf
from app.services.chunking import create_chunks

pdf_path = "data/uploads/dvp.pdf"

pages = extract_text_from_pdf(pdf_path)

chunks = create_chunks(pages)

print("Total pages:", len(pages))
print("Total chunks:", len(chunks))

for chunk in chunks[:10]:
    print("\n--------------------")
    print("Metadata:", chunk["metadata"])
    print("Text:", chunk["text"][:200])