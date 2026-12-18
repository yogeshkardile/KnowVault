from pathlib import Path
from uuid import uuid4
from fastapi import APIRouter, UploadFile, File, HTTPException, Request

from app.core.config import UPLOAD_DIR, PROCESSED_DIR
from app.services.pdf_loader import extract_text_from_pdf
from app.services.chunking import create_chunks
from app.services.embeddings import encode_texts

router = APIRouter(prefix="/api", tags=["Documents"])

MAX_FILE_SIZE = 20 * 1024 * 1024

@router.post("/upload")
async def upload_documents(
    request: Request,
    files: list[UploadFile] = File(...)
):
    if not files:
        raise HTTPException(
            status_code=400,
            detail="Please upload at least one PDF."
        )

    uploaded_documents = []

    upload_dir = Path(UPLOAD_DIR)
    upload_dir.mkdir(parents=True, exist_ok=True)

    # Access the shared vector store from FastAPI application state
    vector_store = request.app.state.vector_store

    for file in files:
        filename = file.filename or "uploaded.pdf"

        if not filename.lower().endswith(".pdf"):
            raise HTTPException(
                status_code=400,
                detail=f"{filename}: Only PDF files are supported."
            )

        content = await file.read()

        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail=f"{filename}: File exceeds 20 MB."
            )

        if not content:
            raise HTTPException(
                status_code=400,
                detail=f"{filename}: Empty file."
            )

        # Generate a unique storage name
        stored_name = f"{uuid4().hex}.pdf"
        pdf_path = upload_dir / stored_name

        try:
            pdf_path.write_bytes(content)

            # Extract PDF text
            pages = extract_text_from_pdf(str(pdf_path))

            if not pages:
                raise ValueError(
                    "No extractable text found in this PDF."
                )

            # Preserve the original filename in source metadata
            for page in pages:
                page["metadata"]["source"] = filename

            # Create chunks
            chunks = create_chunks(pages)

            if not chunks:
                raise ValueError(
                    "No document chunks were generated."
                )

            # Generate embeddings
            texts = [chunk["text"] for chunk in chunks]
            embeddings = encode_texts(texts)

            # Add embeddings and metadata to FAISS
            vector_store.add(embeddings, chunks)

            # Persist updated vector database
            vector_store.save(PROCESSED_DIR)

            uploaded_documents.append({
                "filename": filename,
                "pages": len(pages),
                "chunks": len(chunks),
                "status": "processed"
            })

        except Exception as exc:
            pdf_path.unlink(missing_ok=True)

            raise HTTPException(
                status_code=500,
                detail=f"Failed to process {filename}: {str(exc)}"
            ) from exc

        finally:
            await file.close()

    return {
        "message": "Documents processed successfully.",
        "documents": uploaded_documents,
        "total_documents": len(uploaded_documents),
        "total_chunks": sum(
            doc["chunks"] for doc in uploaded_documents
        )
    }
