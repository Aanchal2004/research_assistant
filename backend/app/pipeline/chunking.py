from __future__ import annotations

from typing import Iterable


def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 150) -> list[str]:
    if not text:
        return []
    chunks: list[str] = []
    start = 0
    length = len(text)
    while start < length:
        end = min(start + chunk_size, length)
        chunks.append(text[start:end])
        start = end - overlap
        if start < 0:
            start = 0
        if start >= length:
            break
    return chunks


def batch_chunks(chunks: Iterable[str], batch_size: int = 16) -> list[list[str]]:
    batch: list[str] = []
    batches: list[list[str]] = []
    for chunk in chunks:
        batch.append(chunk)
        if len(batch) >= batch_size:
            batches.append(batch)
            batch = []
    if batch:
        batches.append(batch)
    return batches
