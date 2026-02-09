from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import List, Optional

from pydantic import BaseModel


# Enums define the fixed vocabulary used across the API/UI.
class OutputType(str, Enum):
    NOTES = "notes"
    BLOG = "blog"
    BOTH = "both"


class DepthLevel(str, Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"


class ProjectStatus(str, Enum):
    DRAFT = "draft"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"


class SessionStatus(str, Enum):
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    PARTIAL = "partial"


class SourcesPreference(str, Enum):
    PAPERS = "papers"
    BLOGS = "blogs"
    ACADEMIC_ONLY = "academic_only"


class OutputVerbosity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class LogLevel(str, Enum):
    INFO = "info"
    WARN = "warn"
    ERROR = "error"


class StepState(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


# Preferences represent clarification choices + system defaults for a session.
class Preferences(BaseModel):
    beginner_friendly: bool = True
    minimal_math: bool = True
    include_examples: bool = True
    exam_oriented: bool = False
    sources_pref: SourcesPreference = SourcesPreference.PAPERS
    max_sources: int = 8
    chunk_size: int = 1000
    output_verbosity: OutputVerbosity = OutputVerbosity.MEDIUM


# Project is the top-level container visible in the sidebar list.
class Project(BaseModel):
    id: str
    title: str
    description: Optional[str] = None
    output_type: OutputType = OutputType.BOTH
    depth: DepthLevel = DepthLevel.BEGINNER
    status: ProjectStatus = ProjectStatus.DRAFT
    created_at: datetime
    updated_at: datetime


# Session is a single automated run of the agent for a project.
class Session(BaseModel):
    id: str
    project_id: str
    run_label: str
    status: SessionStatus = SessionStatus.QUEUED
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None
    preferences: Preferences


# PaperSource identifies where the metadata came from.
class PaperSource(str, Enum):
    ARXIV = "arxiv"
    SEMANTIC_SCHOLAR = "semantic_scholar"


# Paper stores source metadata used for summaries and citations.
class Paper(BaseModel):
    id: str
    project_id: str
    session_id: str
    title: str
    authors: List[str]
    abstract: Optional[str] = None
    year: Optional[int] = None
    venue: Optional[str] = None
    url: str
    pdf_url: Optional[str] = None
    source: PaperSource
    citations_count: Optional[int] = None


# Chunk is the unit embedded into the vector index.
class Chunk(BaseModel):
    id: str
    paper_id: str
    session_id: str
    text: str
    embedding_id: str
    index_version: str


# Citation links output sections back to sources.
class Citation(BaseModel):
    id: str
    paper_id: str
    used_in_section: str
    note_anchor: str


# Note is the primary markdown output for the Notes tab.
class Note(BaseModel):
    id: str
    project_id: str
    session_id: str
    content_markdown: str
    citations: List[Citation]


# LogEvent records progress and decisions for transparency.
class LogEvent(BaseModel):
    id: str
    session_id: str
    timestamp: datetime
    step: str
    message: str
    level: LogLevel = LogLevel.INFO


# API DTOs below are used by FastAPI endpoints.
class CreateProjectRequest(BaseModel):
    title: str
    description: Optional[str] = None
    output_type: OutputType = OutputType.BOTH
    depth: DepthLevel = DepthLevel.BEGINNER


class CreateProjectResponse(BaseModel):
    project: Project
    session: Session


# StepStatus feeds the Agent Progress UI.
class StepStatus(BaseModel):
    step: str
    status: StepState
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None


class SessionStatusResponse(BaseModel):
    session_id: str
    status: SessionStatus
    steps: List[StepStatus]


# NotesResponse powers the Notes tab content.
class NotesResponse(BaseModel):
    session_id: str
    content_markdown: str
    citations: List[Citation]


# SourcesResponse powers the Sources tab list.
class SourcesResponse(BaseModel):
    session_id: str
    papers: List[Paper]
