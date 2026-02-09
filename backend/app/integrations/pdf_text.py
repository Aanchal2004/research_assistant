from __future__ import annotations

from pathlib import Path


def extract_text_from_pdf(path: Path) -> str:
    try:
        import fitz  # PyMuPDF
    except Exception as exc:  # pragma: no cover
        raise RuntimeError("PyMuPDF is required for PDF extraction") from exc

    doc = fitz.open(str(path))
    text_parts: list[str] = []
    for page in doc:
        text_parts.append(page.get_text("text"))
    return "\n".join(text_parts).strip()
