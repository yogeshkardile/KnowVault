
# KnowVault – AI-Powered RAG Document Assistant

KnowVault is an AI-powered document assistant built using **Retrieval-Augmented Generation (RAG)**. It allows users to upload PDF documents and ask questions about their contents using natural language.

Instead of relying only on an LLM's pre-trained knowledge, KnowVault retrieves relevant information from uploaded documents and uses that context to generate accurate, context-aware answers with source citations.

## Features

- **PDF Upload:** Upload and process PDF documents.
- **Text Extraction:** Extract text and page-level metadata using PyMuPDF.
- **Intelligent Chunking:** Split extracted content into smaller chunks for efficient retrieval.
- **Semantic Search:** Generate embeddings using Sentence Transformers.
- **Vector Search:** Store and retrieve document embeddings using FAISS.
- **Persistent Storage:** Save the FAISS index and associated metadata locally.
- **AI-Powered Answers:** Generate context-aware responses using the Groq API.
- **Source Citations:** Display document sources and page references alongside answers.
- **Backend Status:** Check whether the FastAPI backend is connected.
- **Interactive Interface:** Simple frontend built with HTML, CSS, and JavaScript.

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI |
| Frontend | HTML, CSS, JavaScript |
| PDF Processing | PyMuPDF |
| Embedding Model | Sentence Transformers |
| Vector Database | FAISS |
| LLM Integration | Groq API |
| Data Validation | Pydantic |
| Server | Uvicorn |

## System Architecture

KnowVault follows a modular RAG architecture consisting of document ingestion, embedding generation, vector storage, retrieval, and LLM-based answer generation.

### Architecture Diagram

```mermaid
flowchart TB
    A[User] --> B[Frontend<br/>HTML CSS JavaScript]
    B --> C[FastAPI Backend]

    C --> D[Document Upload API]
    D --> E[PDF Loader<br/>PyMuPDF]
    E --> F[Text Extraction]
    F --> G[Text Chunking]
    G --> H[Embedding Model<br/>Sentence Transformers]
    H --> I[FAISS Vector Store]
    I --> J[(Local Persistent Storage)]

    C --> K[Chat API]
    K --> L[Query Embedding]
    L --> M[Retriever]
    M --> I
    I --> N[Relevant Document Chunks]
    N --> O[Prompt Construction]
    O --> P[Groq LLM]
    P --> Q[Answer with Sources]
    Q --> B
```

### Main Components

**1. Document Ingestion**
- Users upload PDF documents through the frontend.
- FastAPI receives the uploaded files.
- PyMuPDF extracts text and page-level information.
- The extracted content is divided into smaller chunks.

**2. Embedding Generation**
- Sentence Transformers converts document chunks into numerical vector representations.
- These embeddings capture semantic meaning and enable similarity-based retrieval.

**3. Vector Storage**
- FAISS stores the generated embeddings.
- Normalized vectors are used with inner-product similarity for cosine-similarity-based retrieval.
- Document metadata is maintained alongside the vectors.
- The index and metadata are persisted locally.

**4. Retrieval Pipeline**
- The user's question is converted into an embedding.
- FAISS searches for the most relevant document chunks.
- The retriever returns matching content along with its metadata.

**5. LLM Response Generation**
- Retrieved chunks are combined with the user's question to construct a context-aware prompt.
- The prompt is sent to the Groq API.
- The LLM generates an answer grounded in the retrieved document context.
- The response includes source references.

## User Flow

The application has two main workflows: document upload and question answering.

### 1. Document Upload Flow

```mermaid
flowchart TD
    A[User opens KnowVault] --> B[Select PDF Documents]
    B --> C[Upload to FastAPI]
    C --> D[Validate PDF Files]
    D --> E[Extract Text]
    E --> F[Generate Chunks]
    F --> G[Generate Embeddings]
    G --> H[Store in FAISS]
    H --> I[Save Index and Metadata]
    I --> J[Display Upload Success]
```

### 2. Question Answering Flow

```mermaid
flowchart TD
    A[User enters a question] --> B[Send Chat Request]
    B --> C[Generate Query Embedding]
    C --> D[Search FAISS Index]
    D --> E[Retrieve Relevant Chunks]
    E --> F[Construct Contextual Prompt]
    F --> G[Send Prompt to Groq LLM]
    G --> H[Generate Answer]
    H --> I[Return Answer and Sources]
    I --> J[Display Response in Frontend]
```

## Project Structure

```text
KnowVault/
│
├── app/
│   ├── api/
│   │   ├── upload.py
│   │   └── chat.py
│   │
│   ├── core/
│   │   └── config.py
│   │
│   ├── schemas/
│   │   └── chat.py
│   │
│   ├── services/
│   │   ├── pdf_loader.py
│   │   ├── chunking.py
│   │   ├── embeddings.py
│   │   ├── vector_store.py
│   │   ├── retriever.py
│   │   └── llm.py
│   │
│   └── main.py
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
│
├── data/
│   ├── uploads/
│   └── processed/
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Installation and Setup

### Prerequisites

- Python 3.12
- Git
- Groq API key

### 1. Clone the Repository

```bash
git clone https://github.com/yogeshkardile/KnowVault.git
cd KnowVault
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root using `.env.example` as a template.

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=your_groq_model
```

Replace the placeholder values with your actual Groq API key and supported model name.

### 5. Run the Backend

```bash
uvicorn app.main:app --reload
```

Backend URL:

`http://127.0.0.1:8000`

API documentation:

`http://127.0.0.1:8000/docs`

### 6. Run the Frontend

Open another terminal:

```bash
cd frontend
python -m http.server 5500
```

Open the application:

`http://127.0.0.1:5500`

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Backend welcome message |
| GET | `/health` | Check backend health and vector count |
| POST | `/api/upload` | Upload and process PDF documents |
| POST | `/api/chat` | Ask questions about uploaded documents |

### Example Chat Request

**POST** `/api/chat`

```json
{
  "query": "What are the main findings in this document?",
  "top_k": 5
}
```

## Storage

KnowVault currently uses local storage for document processing and vector persistence.

- Uploaded PDFs are stored in `data/uploads/` using unique filenames.
- FAISS index and document metadata are stored in `data/processed/`.
- Original filenames are preserved in source metadata for citations.

**Note:** The current implementation uses a shared local vector index. Multi-user isolation, document-level deletion, and cloud-based persistent storage are not implemented yet.

## Future Improvements

- User authentication and document-level access control.
- Multi-user document isolation.
- Document deletion and index management.
- Cloud-based document storage.
- Managed vector database integration.
- Improved retrieval with hybrid search and reranking.
- Deployment with persistent storage.
- Streaming responses for improved chat experience.