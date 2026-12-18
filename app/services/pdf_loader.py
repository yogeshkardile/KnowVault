from pathlib import Path
import fitz

def extract_text_from_pdf(pdf_path: str | Path) -> list[dict]:
    path = Path(pdf_path)

    if not path.exists():
        raise FileNotFoundError(f"PDF file not found: {path}")

    if path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF files are supported.")

    extracted_pages: list[dict] = []
    try:
        with fitz.open(path) as pdf:
            if pdf.is_encrypted:
                raise ValueError("Encrypted PDFs are not supported.")

            for page_index in range(len(pdf)):
                page = pdf[page_index]
                text = getattr(page, "get_text")("text").strip()
                if not text:
                    continue

                extracted_pages.append({
                    "text": text,
                    "metadata": {
                        "source": path.name,
                        "page": page_index + 1,
                    },
                })
    except fitz.FileDataError as error:
        raise ValueError("Invalid or corrupted PDF file.") from error

    return extracted_pages

"""
return format:
[
    {
        "text": "Machine learning is a subset of AI...",
        "metadata": {
            "source": "machine_learning.pdf",
            "page": 1
        }
    },
    {
        "text": "Supervised learning uses labeled data...",
        "metadata": {
            "source": "machine_learning.pdf",
            "page": 2
        }
    },
    {
        "text": "Unsupervised learning identifies patterns...",
        "metadata": {
            "source": "machine_learning.pdf",
            "page": 3
        }
    }
]
"""