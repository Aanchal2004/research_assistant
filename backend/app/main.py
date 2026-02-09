from __future__ import annotations

from datetime import datetime
from typing import Generator, List
from uuid import uuid4

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy.orm import Session

from .config import DATA_DIR
from .db import Base, SessionLocal, engine
from .models import LogEventModel, NoteModel, PaperModel, PreferencesModel, ProjectModel, SessionModel, StepStatusModel
from .pipeline import (
    ArxivSemanticRetriever,
    DefaultTopicNormalizer,
    GeminiChunkEmbedder,
    GeminiSummarizer,
    LocalPdfIngestor,
    PipelineRunner,
    PipelineServices,
    PipelineState,
    PlaceholderPersister,
    SimpleVerifier,
    StructuredNotesWriter,
)
from .pipeline.types import PipelineError
from .vector_schemas import VectorSearchRequest, VectorSearchResponse, VectorSearchResult
from .integrations.chroma_store import ChromaUnavailable, get_client, get_collection, query_collection
from .integrations.gemini import embed_texts
from .config import CHROMA_DIR, GEMINI_API_KEY, GEMINI_EMBED_MODEL
from .schemas import (
    CreateProjectRequest,
    CreateProjectResponse,
    NotesResponse,
    Paper,
    Preferences,
    Project,
    Session as SessionSchema,
    SessionStatusResponse,
    SourcesResponse,
    Session,
    StepState,
    StepStatus,
)

app = FastAPI(title="Research Assistant API", version="0.1.0")


def init_db() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    Base.metadata.create_all(bind=engine)


@app.on_event("startup")
def on_startup() -> None:
    init_db()


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def project_to_schema(model: ProjectModel) -> Project:
    return Project(
        id=model.id,
        title=model.title,
        description=model.description,
        output_type=model.output_type,
        depth=model.depth,
        status=model.status,
        created_at=model.created_at,
        updated_at=model.updated_at,
    )


def session_to_schema(model: SessionModel, prefs: Preferences) -> SessionSchema:
    return SessionSchema(
        id=model.id,
        project_id=model.project_id,
        run_label=model.run_label,
        status=model.status,
        started_at=model.started_at,
        finished_at=model.finished_at,
        preferences=prefs,
    )


def preferences_to_schema(model: PreferencesModel) -> Preferences:
    return Preferences(
        beginner_friendly=model.beginner_friendly,
        minimal_math=model.minimal_math,
        include_examples=model.include_examples,
        exam_oriented=model.exam_oriented,
        sources_pref=model.sources_pref,
        max_sources=model.max_sources,
        chunk_size=model.chunk_size,
        output_verbosity=model.output_verbosity,
    )


def paper_to_schema(model: PaperModel) -> Paper:
    authors = [a.strip() for a in model.authors.split("|") if a.strip()]
    return Paper(
        id=model.id,
        project_id=model.project_id,
        session_id=model.session_id,
        title=model.title,
        authors=authors,
        abstract=model.abstract,
        year=model.year,
        venue=model.venue,
        url=model.url,
        pdf_url=model.pdf_url,
        source=model.source,
        citations_count=model.citations_count,
    )


@app.post("/projects", response_model=CreateProjectResponse)
def create_project(payload: CreateProjectRequest, db: Session = Depends(get_db)) -> CreateProjectResponse:
    now = datetime.utcnow()
    project_id = str(uuid4())
    session_id = str(uuid4())

    project = ProjectModel(
        id=project_id,
        title=payload.title,
        description=payload.description,
        output_type=payload.output_type,
        depth=payload.depth,
        status="draft",
        created_at=now,
        updated_at=now,
    )
    session = SessionModel(
        id=session_id,
        project_id=project_id,
        run_label="Run #1",
        status="queued",
        started_at=None,
        finished_at=None,
    )
    preferences = PreferencesModel(
        session_id=session_id,
        beginner_friendly=True,
        minimal_math=True,
        include_examples=True,
        exam_oriented=False,
        sources_pref="papers",
        max_sources=8,
        chunk_size=1000,
        output_verbosity="medium",
    )

    db.add(project)
    db.add(session)
    db.add(preferences)
    db.commit()

    return CreateProjectResponse(
        project=project_to_schema(project),
        session=session_to_schema(session, preferences_to_schema(preferences)),
    )


@app.get("/projects", response_model=List[Project])
def list_projects(db: Session = Depends(get_db)) -> List[Project]:
    projects = db.query(ProjectModel).order_by(ProjectModel.updated_at.desc()).all()
    return [project_to_schema(p) for p in projects]


@app.get("/projects/{project_id}", response_model=Project)
def get_project(project_id: str, db: Session = Depends(get_db)) -> Project:
    project = db.query(ProjectModel).filter(ProjectModel.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project_to_schema(project)


@app.get("/projects/{project_id}/sessions", response_model=List[SessionSchema])
def list_project_sessions(project_id: str, db: Session = Depends(get_db)) -> List[SessionSchema]:
    sessions = db.query(SessionModel).filter(SessionModel.project_id == project_id).all()
    results: list[SessionSchema] = []
    for session in sessions:
        prefs = db.query(PreferencesModel).filter(PreferencesModel.session_id == session.id).first()
        if not prefs:
            continue
        results.append(session_to_schema(session, preferences_to_schema(prefs)))
    return results


@app.get("/sessions/{session_id}", response_model=SessionStatusResponse)
def get_session_status(session_id: str, db: Session = Depends(get_db)) -> SessionStatusResponse:
    session = db.query(SessionModel).filter(SessionModel.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return SessionStatusResponse(session_id=session_id, status=session.status, steps=[])


@app.get("/sessions/{session_id}/notes", response_model=NotesResponse)
def get_notes(session_id: str, db: Session = Depends(get_db)) -> NotesResponse:
    note = db.query(NoteModel).filter(NoteModel.session_id == session_id).first()
    if not note:
        raise HTTPException(status_code=404, detail="Notes not found")
    return NotesResponse(session_id=session_id, content_markdown=note.content_markdown, citations=[])


@app.get("/sessions/{session_id}/sources", response_model=SourcesResponse)
def get_sources(session_id: str, db: Session = Depends(get_db)) -> SourcesResponse:
    papers = db.query(PaperModel).filter(PaperModel.session_id == session_id).all()
    return SourcesResponse(session_id=session_id, papers=[paper_to_schema(p) for p in papers])


@app.get("/sessions/{session_id}/logs", response_model=List[dict])
def get_session_logs(session_id: str, db: Session = Depends(get_db)) -> List[dict]:
    logs = (
        db.query(LogEventModel)
        .filter(LogEventModel.session_id == session_id)
        .order_by(LogEventModel.timestamp.asc())
        .all()
    )
    return [
        {
            "timestamp": log.timestamp.isoformat(),
            "step": log.step,
            "message": log.message,
            "level": log.level,
        }
        for log in logs
    ]


@app.get("/sessions/{session_id}/steps", response_model=List[dict])
def get_session_steps(session_id: str, db: Session = Depends(get_db)) -> List[dict]:
    steps = (
        db.query(StepStatusModel)
        .filter(StepStatusModel.session_id == session_id)
        .order_by(StepStatusModel.id.asc())
        .all()
    )
    return [
        {
            "step": step.step,
            "status": step.status,
            "started_at": step.started_at.isoformat() if step.started_at else None,
            "finished_at": step.finished_at.isoformat() if step.finished_at else None,
            "error": step.error,
        }
        for step in steps
    ]

@app.post("/vector/search", response_model=VectorSearchResponse)
def vector_search(payload: VectorSearchRequest) -> VectorSearchResponse:
    if not GEMINI_API_KEY:
        raise HTTPException(status_code=400, detail="GEMINI_API_KEY not set")
    try:
        client = get_client(CHROMA_DIR)
    except ChromaUnavailable as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    collection = get_collection(client, name=f"session-{payload.session_id}")
    query_vec = embed_texts([payload.query], api_key=GEMINI_API_KEY, model=GEMINI_EMBED_MODEL)[0]
    result = query_collection(collection, query_embeddings=[query_vec], n_results=payload.top_k)

    ids = result.get("ids", [[]])[0]
    documents = result.get("documents", [[]])[0]
    metadatas = result.get("metadatas", [[]])[0]
    distances = result.get("distances", [[]])[0]

    results = []
    for idx, doc, meta, dist in zip(ids, documents, metadatas, distances):
        results.append(
            VectorSearchResult(
                id=idx,
                document=doc,
                metadata=meta or {},
                score=None if dist is None else float(dist),
            )
        )

    return VectorSearchResponse(session_id=payload.session_id, results=results)


@app.post("/pipeline/run/{session_id}", response_model=SessionStatusResponse)
def run_pipeline(session_id: str, db: Session = Depends(get_db)) -> SessionStatusResponse:
    session = db.query(SessionModel).filter(SessionModel.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    session.status = "running"
    session.started_at = datetime.utcnow()
    db.commit()

    services = PipelineServices(
        normalizer=DefaultTopicNormalizer(),
        retriever=ArxivSemanticRetriever(),
        ingestor=LocalPdfIngestor(),
        embedder=GeminiChunkEmbedder(),
        summarizer=GeminiSummarizer(),
        verifier=SimpleVerifier(),
        notes_writer=StructuredNotesWriter(),
        persister=PlaceholderPersister(),
    )
    runner = PipelineRunner(services)
    state = PipelineState(project_id=session.project_id, session_id=session.id)
    try:
        runner.run(state)
    except PipelineError as exc:
        session.status = "failed"
        session.finished_at = datetime.utcnow()
        db.commit()
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    for step in state.step_states:
        db.add(
            StepStatusModel(
                session_id=session.id,
                step=step.name.value,
                status=step.status.value,
                started_at=step.started_at,
                finished_at=step.finished_at,
                error=step.error,
            )
        )

    if state.notes_markdown:
        note = NoteModel(
            id=str(uuid4()),
            project_id=session.project_id,
            session_id=session.id,
            content_markdown=state.notes_markdown,
        )
        db.add(note)

    for paper in state.papers:
        paper_model = PaperModel(
            id=paper.get("id", str(uuid4())),
            project_id=session.project_id,
            session_id=session.id,
            title=paper.get("title", ""),
            authors="|".join(paper.get("authors", [])),
            abstract=paper.get("abstract"),
            year=paper.get("year"),
            venue=paper.get("venue"),
            url=paper.get("url", ""),
            pdf_url=paper.get("pdf_url"),
            source=paper.get("source", "arxiv"),
            citations_count=paper.get("citations_count"),
        )
        db.add(paper_model)

        model_usage = paper.get("model_usage", {})
        for key, value in model_usage.items():
            db.add(
                LogEventModel(
                    id=str(uuid4()),
                    session_id=session.id,
                    timestamp=datetime.utcnow(),
                    step="model_usage",
                    message=f"{key}:{value}",
                    level="info",
                )
            )

    session.status = "completed"
    session.finished_at = datetime.utcnow()
    db.commit()

    return SessionStatusResponse(session_id=session.id, status=session.status, steps=[])
