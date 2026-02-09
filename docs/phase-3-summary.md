# Phase 3 Summary (Pipeline)

## What Phase 3 Covers
Phase 3 builds the agent pipeline: retrieval → ingestion → chunking/embedding → summarization → verification → notes.

## Current Status
Phase 3 is complete at MVP level with real retrieval and minimal verification.

## Implemented Components

### Pipeline Core
- `backend/app/pipeline/types.py`
  - `PipelineState`, step enums, error types
- `backend/app/pipeline/tracking.py`
  - Step tracker + log collector
- `backend/app/pipeline/runner.py`
  - Orchestrates the pipeline steps

### Retrieval + Ingestion
- `backend/app/integrations/arxiv.py`
  - arXiv API query + XML parsing
- `backend/app/integrations/semantic_scholar.py`
  - Optional metadata enrichment
- `backend/app/integrations/pdf_download.py`
  - Download PDFs to local cache
- `backend/app/integrations/pdf_text.py`
  - Extract text with PyMuPDF

### Chunking + Vector Storage
- `backend/app/pipeline/chunking.py`
  - Simple chunker with overlap
- `backend/app/integrations/chroma_store.py`
  - Chroma client + collection helpers
- `backend/app/pipeline/services.py`
  - `GeminiChunkEmbedder` stores vectors in Chroma

### Summarization + Notes
- `backend/app/integrations/gemini.py`
  - Gemini text + embeddings via REST
- `backend/app/pipeline/services.py`
  - `GeminiSummarizer`
  - `SimpleVerifier`
  - `StructuredNotesWriter`

## How the Pipeline Runs
1. Normalize topic (placeholder; to be replaced with project data)
2. Retrieve papers from arXiv
3. Download PDFs
4. Extract text
5. Chunk + embed → store in Chroma
6. Summarize (Gemini)
7. Verify (simple overlap heuristic)
8. Generate structured notes

## Local Storage
- SQLite: `backend/data/app.db`
- PDFs: `backend/data/pdfs/`
- Chroma: `backend/data/chroma/`

## Environment Variables
- `GEMINI_API_KEY`
- `GEMINI_TEXT_MODEL` (default: `gemini-flash-latest`)
- `GEMINI_EMBED_MODEL` (default: `gemini-embedding-001`)
- `SEMANTIC_SCHOLAR_API_KEY` (optional)

## Current Limitations
- Topic normalizer uses placeholder query
- Verification is naive (title-term overlap)
- No structured notes editing yet

## Next Steps (Phase 4)
- API polish (status transitions, exports)
- Session history endpoints
- Better error reporting for partial failures
