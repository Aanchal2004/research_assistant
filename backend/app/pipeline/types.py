from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, List


class StepName(str, Enum):
    NORMALIZE_TOPIC = "normalize_topic"
    RETRIEVE_SOURCES = "retrieve_sources"
    INGEST_PDFS = "ingest_pdfs"
    CHUNK_EMBED = "chunk_embed"
    SUMMARIZE = "summarize"
    VERIFY = "verify"
    GENERATE_NOTES = "generate_notes"
    PERSIST = "persist"


class StepStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class StepState:
    name: StepName
    status: StepStatus = StepStatus.PENDING
    started_at: datetime | None = None
    finished_at: datetime | None = None
    error: str | None = None


@dataclass
class PipelineState:
    project_id: str
    session_id: str
    query: str | None = None
    filters: dict[str, Any] = field(default_factory=dict)
    papers: list[dict[str, Any]] = field(default_factory=list)
    raw_text: dict[str, str] = field(default_factory=dict)
    summaries: dict[str, Any] = field(default_factory=dict)
    verification: dict[str, Any] = field(default_factory=dict)
    notes_markdown: str | None = None
    step_states: list[StepState] = field(default_factory=list)


class PipelineError(Exception):
    pass
