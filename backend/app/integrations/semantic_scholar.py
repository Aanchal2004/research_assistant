from __future__ import annotations

from typing import Any

from .http import get_json


def enrich_with_semantic_scholar(papers: list[dict[str, Any]], api_key: str | None = None) -> None:
    if not papers:
        return

    headers = {"x-api-key": api_key} if api_key else None
    for paper in papers:
        arxiv_id = paper.get("id")
        if not arxiv_id:
            continue
        url = (
            "https://api.semanticscholar.org/graph/v1/paper/"
            f"ARXIV:{arxiv_id}?fields=venue,citationCount"
        )
        try:
            data = get_json(url, headers=headers)
        except Exception:
            continue
        paper["venue"] = data.get("venue")
        paper["citations_count"] = data.get("citationCount")
        paper["source"] = "semantic_scholar"
