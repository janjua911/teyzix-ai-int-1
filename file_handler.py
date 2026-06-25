"""
File Input System — handles .txt and .pdf documents.
Task ID: AI-INT-1
"""

import os


def load_text_file(path: str) -> str:
    """Load plain text from a .txt file."""
    if not os.path.exists(path):
        raise FileNotFoundError(f"File not found: {path}")
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()


def load_pdf_file(path: str) -> str:
    """Extract text from a PDF file using PyPDF2."""
    try:
        import PyPDF2
    except ImportError:
        raise ImportError("PyPDF2 is required for PDF support. Run: pip install PyPDF2")

    if not os.path.exists(path):
        raise FileNotFoundError(f"File not found: {path}")

    text = ""
    with open(path, "rb") as f:
        reader = PyPDF2.PdfReader(f)
        for page in reader.pages:
            extracted = page.extract_text()
            if extracted:
                text += extracted + "\n"

    if not text.strip():
        raise ValueError("Could not extract text from PDF. It may be scanned/image-based.")

    return text


def load_document(path: str) -> str:
    """
    Auto-detect file type and load text content.

    Supports: .txt, .pdf
    """
    ext = os.path.splitext(path)[-1].lower()
    if ext == ".txt":
        return load_text_file(path)
    elif ext == ".pdf":
        return load_pdf_file(path)
    else:
        raise ValueError(f"Unsupported file type: '{ext}'. Supported: .txt, .pdf")


def export_summary(summary: str, output_path: str) -> None:
    """Save summary text to a .txt file."""
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(summary)
    print(f"[✓] Summary exported to: {output_path}")
