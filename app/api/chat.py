from fastapi import APIRouter, HTTPException, Request
from app.schemas.chat import ChatRequest
from app.services.retriever import retrieve_documents
from app.services.llm import generate_answer

router = APIRouter(prefix="/api", tags=["Chat"])


@router.post("/chat")
def chat(request: ChatRequest, app_request: Request):

    vector_store = app_request.app.state.vector_store

    if vector_store.index.ntotal == 0:
        raise HTTPException(
            status_code=400,
            detail="Please upload documents before asking questions."
        )

    try:
        # Step 1: Retrieve relevant chunks
        retrieved_chunks = retrieve_documents(
            query=request.query,
            vector_store=vector_store,
            top_k=request.top_k
        )

        if not retrieved_chunks:
            return {
                "answer": "I couldn't find relevant information in the uploaded documents.",
                "sources": [],
                "model": None
            }

        # Step 2: Generate answer
        result = generate_answer(
            query=request.query,
            retrieved_chunks=retrieved_chunks
        )

        return result

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc)
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate answer: {str(exc)}"
        ) from exc
