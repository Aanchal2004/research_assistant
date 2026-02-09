from __future__ import annotations

from typing import Any

from .http import post_json


def generate_text(prompt: str, api_key: str, model: str) -> str:
    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"{model}:generateContent?key={api_key}"
    )
    payload = {"contents": [{"parts": [{"text": prompt}]}]}
    data = post_json(url, payload)
    candidates = data.get("candidates", [])
    if not candidates:
        return ""
    parts = candidates[0].get("content", {}).get("parts", [])
    return " ".join(part.get("text", "") for part in parts).strip()


def embed_texts(texts: list[str], api_key: str, model: str) -> list[list[float]]:
    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"{model}:embedContent?key={api_key}"
    )
    vectors: list[list[float]] = []
    for text in texts:
        payload: dict[str, Any] = {"content": {"parts": [{"text": text}]}}
        data = post_json(url, payload)
        embedding = data.get("embedding", {}).get("values", [])
        vectors.append(embedding)
    return vectors
