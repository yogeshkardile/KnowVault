from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.upload import router as upload_router
from app.api.chat import router as chat_router
from app.core.config import PROCESSED_DIR
from app.services.vector_store import VectorStore


def initialize_vector_store():
    processed_dir = Path(PROCESSED_DIR)

    try:
        return VectorStore.load(str(processed_dir))
    except FileNotFoundError:
        return VectorStore(dimension=384)


vector_store = initialize_vector_store()

app = FastAPI(
    title="KnowVault",
    description="Intelligent Document Assistant powered by RAG",
    version="1.0.0"
)

app.state.vector_store = vector_store

# Frontend development origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

app.include_router(upload_router)
app.include_router(chat_router)

@app.get("/")
def home():
    return {
        "message": "Welcome to KnowVault!",
        "status": "running"
    }

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "vectors": vector_store.index.ntotal
    }