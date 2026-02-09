from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .db import Base
from .schemas import (
    DepthLevel,
    LogLevel,
    OutputType,
    OutputVerbosity,
    PaperSource,
    ProjectStatus,
    SessionStatus,
    SourcesPreference,
)


# ProjectModel is the top-level container visible in the UI.
class ProjectModel(Base):
    __tablename__ = "projects"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    title: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    output_type: Mapped[OutputType] = mapped_column(Enum(OutputType), nullable=False)
    depth: Mapped[DepthLevel] = mapped_column(Enum(DepthLevel), nullable=False)
    status: Mapped[ProjectStatus] = mapped_column(Enum(ProjectStatus), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)

    # One project can have multiple sessions/runs.
    sessions: Mapped[list["SessionModel"]] = relationship(back_populates="project")


# SessionModel represents a single automated run for a project.
class SessionModel(Base):
    __tablename__ = "sessions"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id"), nullable=False)
    run_label: Mapped[str] = mapped_column(String, nullable=False)
    status: Mapped[SessionStatus] = mapped_column(Enum(SessionStatus), nullable=False)
    started_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    # One-to-one clarification preferences for the session.
    preferences: Mapped["PreferencesModel"] = relationship(back_populates="session", uselist=False)
    project: Mapped["ProjectModel"] = relationship(back_populates="sessions")
    papers: Mapped[list["PaperModel"]] = relationship(back_populates="session")
    logs: Mapped[list["LogEventModel"]] = relationship(back_populates="session")
    steps: Mapped[list["StepStatusModel"]] = relationship(back_populates="session")
    notes: Mapped[list["NoteModel"]] = relationship(back_populates="session")


# PreferencesModel stores clarification toggles and system defaults per session.
class PreferencesModel(Base):
    __tablename__ = "preferences"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    session_id: Mapped[str] = mapped_column(ForeignKey("sessions.id"), nullable=False, unique=True)
    beginner_friendly: Mapped[bool] = mapped_column(nullable=False, default=True)
    minimal_math: Mapped[bool] = mapped_column(nullable=False, default=True)
    include_examples: Mapped[bool] = mapped_column(nullable=False, default=True)
    exam_oriented: Mapped[bool] = mapped_column(nullable=False, default=False)
    sources_pref: Mapped[SourcesPreference] = mapped_column(Enum(SourcesPreference), nullable=False)
    max_sources: Mapped[int] = mapped_column(Integer, nullable=False)
    chunk_size: Mapped[int] = mapped_column(Integer, nullable=False)
    output_verbosity: Mapped[OutputVerbosity] = mapped_column(Enum(OutputVerbosity), nullable=False)

    session: Mapped["SessionModel"] = relationship(back_populates="preferences")


# PaperModel stores source metadata for summaries and citations.
class PaperModel(Base):
    __tablename__ = "papers"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id"), nullable=False)
    session_id: Mapped[str] = mapped_column(ForeignKey("sessions.id"), nullable=False)
    title: Mapped[str] = mapped_column(Text, nullable=False)
    authors: Mapped[str] = mapped_column(Text, nullable=False)
    abstract: Mapped[str | None] = mapped_column(Text, nullable=True)
    year: Mapped[int | None] = mapped_column(Integer, nullable=True)
    venue: Mapped[str | None] = mapped_column(Text, nullable=True)
    url: Mapped[str] = mapped_column(Text, nullable=False)
    pdf_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    source: Mapped[PaperSource] = mapped_column(Enum(PaperSource), nullable=False)
    citations_count: Mapped[int | None] = mapped_column(Integer, nullable=True)

    session: Mapped["SessionModel"] = relationship(back_populates="papers")


# NoteModel stores the markdown output for the Notes tab.
class NoteModel(Base):
    __tablename__ = "notes"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id"), nullable=False)
    session_id: Mapped[str] = mapped_column(ForeignKey("sessions.id"), nullable=False)
    content_markdown: Mapped[str] = mapped_column(Text, nullable=False)

    session: Mapped["SessionModel"] = relationship(back_populates="notes")
    citations: Mapped[list["CitationModel"]] = relationship(back_populates="note")


# CitationModel maps note sections back to papers.
class CitationModel(Base):
    __tablename__ = "citations"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    note_id: Mapped[str] = mapped_column(ForeignKey("notes.id"), nullable=False)
    paper_id: Mapped[str] = mapped_column(ForeignKey("papers.id"), nullable=False)
    used_in_section: Mapped[str] = mapped_column(String, nullable=False)
    note_anchor: Mapped[str] = mapped_column(String, nullable=False)

    note: Mapped["NoteModel"] = relationship(back_populates="citations")


# LogEventModel records pipeline events for transparency and debugging.
class LogEventModel(Base):
    __tablename__ = "log_events"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    session_id: Mapped[str] = mapped_column(ForeignKey("sessions.id"), nullable=False)
    timestamp: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    step: Mapped[str] = mapped_column(String, nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    level: Mapped[LogLevel] = mapped_column(Enum(LogLevel), nullable=False)

    session: Mapped["SessionModel"] = relationship(back_populates="logs")


class StepStatusModel(Base):
    __tablename__ = "step_status"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    session_id: Mapped[str] = mapped_column(ForeignKey("sessions.id"), nullable=False)
    step: Mapped[str] = mapped_column(String, nullable=False)
    status: Mapped[str] = mapped_column(String, nullable=False)
    started_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    error: Mapped[str | None] = mapped_column(Text, nullable=True)

    session: Mapped["SessionModel"] = relationship(back_populates="steps")
