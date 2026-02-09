# Storage Strategy (MVP -> Production)

## Goals
- Start fast with local, low-ops storage
- Keep a clean migration path to production
- Separate vector data from relational data

## MVP (Local)
- Relational data: SQLite
  - ORM: SQLAlchemy or SQLModel
  - Migrations: Alembic
  - File: backend/data/app.db
- Vector data: Chroma local persistence
  - Directory: backend/data/chroma
- Files: PDFs and raw text cache
  - Directory: backend/data/pdfs
  - Optional text cache: backend/data/text

## Production Path
- Relational data: Postgres
  - Same ORM models + Alembic migrations
- Vector data: Chroma (self-hosted) or Pinecone (managed)
- Files: object storage (S3-compatible)

## Rationale
- SQLite is fast for MVP and keeps setup minimal
- Alembic makes the transition to Postgres safe and standard
- Vector DB stays independent from relational DB

## Non-Goals (MVP)
- Multi-tenant auth
- Horizontal scaling
- Background workers (can be added later)
