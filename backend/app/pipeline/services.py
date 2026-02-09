from __future__ import annotations

from datetime import datetime
from pathlib import Path

from ..config import (
    CHROMA_DIR,
    GEMINI_API_KEY,
    GEMINI_EMBED_MODEL,
    GEMINI_TEXT_MODEL,
    SEMANTIC_SCHOLAR_API_KEY,
)
from ..integrations.arxiv import search_arxiv
from ..integrations.chroma_store import ChromaUnavailable, add_embeddings, get_client, get_collection
from ..integrations.gemini import embed_texts, generate_text
from ..integrations.pdf_download import ensure_pdfs
from ..integrations.pdf_text import extract_text_from_pdf
from ..integrations.semantic_scholar import enrich_with_semantic_scholar
from .chunking import batch_chunks, chunk_text
from .types import PipelineState


class DefaultTopicNormalizer:
    """Builds a simple query from the project title/description."""

    def __call__(self, state: PipelineState) -> None:
        if state.query:
            return
        # Placeholder: replace with project title/description once available in state.
        state.query = "research topic"
        state.filters = {}


class ArxivSemanticRetriever:
    """Retrieve papers from arXiv and enrich with Semantic Scholar metadata."""

    def __call__(self, state: PipelineState) -> None:
        if state.papers:
            return
        papers = search_arxiv(state.query or "", max_results=state.filters.get("max_sources", 8))
        enrich_with_semantic_scholar(papers, api_key=SEMANTIC_SCHOLAR_API_KEY or None)
        ensure_pdfs(papers, Path("backend/data/pdfs"))
        state.papers = papers


class LocalPdfIngestor:
    """Ingest PDFs already available on disk and extract text."""

    def __call__(self, state: PipelineState) -> None:
        for paper in state.papers:
            pdf_path = paper.get("pdf_path")
            if not pdf_path:
                continue
            try:
                text = extract_text_from_pdf(Path(pdf_path))
            except Exception as exc:
                paper["pdf_error"] = str(exc)
                continue
            state.raw_text[paper["id"]] = text


class GeminiChunkEmbedder:
    """Embed chunks with Gemini (placeholder chunking logic)."""

    def __call__(self, state: PipelineState) -> None:
        if not GEMINI_API_KEY:
            return
        try:
            client = get_client(CHROMA_DIR)
        except ChromaUnavailable as exc:
            for paper in state.papers:
                paper["embed_error"] = str(exc)
            return

        collection = get_collection(client, name=f"session-{state.session_id}")

        for paper_id, text in state.raw_text.items():
            chunks = chunk_text(text, chunk_size=1000, overlap=150)
            if not chunks:
                continue
            try:
                for paper in state.papers:
                    if paper.get("id") == paper_id:
                        paper.setdefault("model_usage", {})["embedding"] = GEMINI_EMBED_MODEL
                        break
                batches = batch_chunks(chunks, batch_size=8)
                for batch_index, batch in enumerate(batches):
                    embeddings = embed_texts(batch, api_key=GEMINI_API_KEY, model=GEMINI_EMBED_MODEL)
                    ids = [f"{paper_id}-{batch_index}-{i}" for i in range(len(batch))]
                    metadatas = [{"paper_id": paper_id} for _ in batch]
                    add_embeddings(collection, ids=ids, embeddings=embeddings, documents=batch, metadatas=metadatas)
            except Exception as exc:
                # Skip embedding errors for MVP; record on paper for inspection.
                for paper in state.papers:
                    if paper.get("id") == paper_id:
                        paper["embed_error"] = str(exc)
                        break
                continue


class GeminiSummarizer:
    """Summarize papers using Gemini text generation."""

    def __call__(self, state: PipelineState) -> None:
        if not GEMINI_API_KEY:
            return
        for paper in state.papers:
            abstract = paper.get("abstract") or ""
            prompt = f"Summarize for beginners in 3-5 bullets:\\n{abstract}"
            try:
                paper.setdefault("model_usage", {})["summary"] = GEMINI_TEXT_MODEL
                summary = generate_text(prompt, api_key=GEMINI_API_KEY, model=GEMINI_TEXT_MODEL)
            except Exception as exc:
                paper["summary_error"] = str(exc)
                continue
            state.summaries[paper["id"]] = {"summary": summary, "key_points": []}


class SimpleVerifier:
    """Naive cross-paper comparison using overlapping title terms."""

    def __call__(self, state: PipelineState) -> None:
        terms_by_paper: dict[str, list[str]] = {}
        for paper in state.papers:
            title = (paper.get("title") or "").lower()
            terms = [t for t in title.replace("-", " ").split() if len(t) > 3]
            terms_by_paper[paper.get("id", "")] = terms[:6]

        all_terms: list[str] = []
        for terms in terms_by_paper.values():
            all_terms.extend(terms)
        common_terms = [t for t in set(all_terms) if all_terms.count(t) > 1]

        state.verification = {
            "common_terms": sorted(common_terms),
            "terms_by_paper": terms_by_paper,
        }


class StructuredNotesWriter:
    """Generate a simple structured markdown report with citations."""

    def __call__(self, state: PipelineState) -> None:
        lines: list[str] = []
        lines.append("# Research Notes")
        lines.append("")

        if state.verification.get("common_terms"):
            lines.append("## Common Themes")
            for term in state.verification["common_terms"]:
                lines.append(f"- {term}")
            lines.append("")

        lines.append("## Paper Summaries")
        for paper in state.papers:
            paper_id = paper.get("id", "unknown")
            title = paper.get("title", "Untitled")
            summary = state.summaries.get(paper_id, {}).get("summary")
            if not summary:
                summary = (paper.get("abstract") or "").strip()
            if not summary:
                summary = "Summary unavailable."
            lines.append(f"### {title}")
            lines.append(summary)
            lines.append(f"Citation: [{paper_id}]")
            lines.append("")

        lines.append("## Sources")
        for paper in state.papers:
            paper_id = paper.get("id", "unknown")
            url = paper.get("url", "")
            lines.append(f"- [{paper_id}] {url}")

        state.notes_markdown = "\n".join(lines)


class PlaceholderPersister:
    """Placeholder persister; replace with DB + file persistence."""

    def __call__(self, state: PipelineState) -> None:
        return None
