"""
Utility functions for PDF text extraction.
"""

from pathlib import Path
import pdfplumber

def extract_text_from_pdf(path: Path) -> str:
    """
    Extract all text from a PDF as a single string.

    Parameters
    ----------
    path : Path
        Path to the PDF file.

    Returns
    -------
    str
        Concatenated text from all pages.
    """
    path = Path(path)
    text_parts = []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            text = page.extract_text() or ""
            text_parts.append(text)
    return "\n".join(text_parts)
