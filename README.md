# Research Assistant Agent

A calm, professional research workspace where AI agents autonomously plan, retrieve, verify, and write — while the user stays in control.

This project builds an end‑to‑end **agentic research assistant** that:
- accepts a topic
- retrieves academic papers
- summarizes and verifies sources
- stores embeddings in a vector DB
- generates structured notes with citations

The focus is on **transparency**, **traceability**, and **research‑first UX** (not a chat app).

## Core Use Case
Students and researchers waste hours finding papers, extracting context, and synthesizing notes. This tool automates that workflow:

1. User creates a project with a topic.
2. Agent retrieves papers (arXiv + Semantic Scholar metadata).
3. PDFs are downloaded and text is extracted.
4. Content is chunked and embedded into Chroma.
5. Gemini summarizes and drafts structured notes.
6. Outputs are stored and exposed through APIs.

## Architecture Overview
**Backend:** FastAPI + SQLAlchemy + SQLite + Alembic
**Pipeline:** Multi‑step agent with retrieval, ingestion, embedding, summarization, verification, notes
**Vector DB:** Chroma (local)
**LLM:** Gemini (text + embeddings)
**Frontend:** React + Tailwind (planned)

## Product Design Principles
- Calm and structured UI
- No chat UI or chat metaphors
- Visible agent steps and logs
- Sources + citations are first‑class

## Implemented So Far

### Documentation
- `docs/state-map.md` (UX state map + transitions)
- `docs/domain-model.md` (core entities)
- `docs/storage-strategy.md` (local → cloud path)
- `docs/schemas.md` (Pydantic schemas)
- `docs/pipeline-design.md` (pipeline design)
- `docs/phase-3-summary.md` (Phase 3 recap)

### Backend Core
- SQLAlchemy models + SQLite DB
- Alembic migrations (`0001_initial`, `0002_step_status`)
- FastAPI app with core endpoints

### Pipeline (Phase 3)
- arXiv retrieval + Semantic Scholar enrichment
- PDF download + text extraction
- Chunking + Gemini embeddings
- Chroma storage per session
- Gemini summarization
- Simple verification
- Structured notes writer

### APIs
- `POST /projects`
- `GET /projects`
- `GET /projects/{id}`
- `GET /projects/{id}/sessions`
- `POST /pipeline/run/{session_id}`
- `GET /sessions/{id}`
- `GET /sessions/{id}/notes`
- `GET /sessions/{id}/sources`
- `GET /sessions/{id}/logs`
- `GET /sessions/{id}/steps`
- `POST /vector/search`

## Local Setup (MVP)

### Requirements
- Python 3.11+
- `pip install fastapi uvicorn sqlalchemy alembic pydantic chromadb pymupdf`

### Environment Variables
```
GEMINI_API_KEY=...
GEMINI_TEXT_MODEL=gemini-flash-latest
GEMINI_EMBED_MODEL=gemini-embedding-001
SEMANTIC_SCHOLAR_API_KEY=...   # optional
```

### Run
```
python -m uvicorn backend.app.main:app --reload
```

### Quick Smoke Test
```
$resp = Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/projects \
  -ContentType "application/json" \
  -Body '{"title":"Diffusion Models","description":"Beginner overview","output_type":"notes","depth":"beginner"}'

Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/pipeline/run/$($resp.session.id)
```

### Notes
- If you add new migrations, run:
  - `cd backend`
  - `alembic upgrade head`
- For quick dev reset:
  - delete `backend/data/app.db`

## Roadmap
- Phase 4: API polish + exports + robust status transitions
- Phase 5: Frontend UI (React + Tailwind)
- Phase 6: Deployment (Render/Vercel)

---
