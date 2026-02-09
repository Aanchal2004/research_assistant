"""Initial schema

Revision ID: 0001_initial
Revises: 
Create Date: 2026-02-09
"""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


# Enum definitions are kept in migration for reproducibility.
output_type_enum = sa.Enum("notes", "blog", "both", name="output_type")
depth_level_enum = sa.Enum("beginner", "intermediate", "advanced", name="depth_level")
project_status_enum = sa.Enum("draft", "in_progress", "completed", "failed", name="project_status")
session_status_enum = sa.Enum("queued", "running", "completed", "failed", "partial", name="session_status")
sources_pref_enum = sa.Enum("papers", "blogs", "academic_only", name="sources_preference")
output_verbosity_enum = sa.Enum("low", "medium", "high", name="output_verbosity")
paper_source_enum = sa.Enum("arxiv", "semantic_scholar", name="paper_source")
log_level_enum = sa.Enum("info", "warn", "error", name="log_level")


def upgrade() -> None:
    op.create_table(
        "projects",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("title", sa.String(), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("output_type", output_type_enum, nullable=False),
        sa.Column("depth", depth_level_enum, nullable=False),
        sa.Column("status", project_status_enum, nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
    )

    op.create_table(
        "sessions",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("project_id", sa.String(), sa.ForeignKey("projects.id"), nullable=False),
        sa.Column("run_label", sa.String(), nullable=False),
        sa.Column("status", session_status_enum, nullable=False),
        sa.Column("started_at", sa.DateTime(), nullable=True),
        sa.Column("finished_at", sa.DateTime(), nullable=True),
    )

    op.create_table(
        "preferences",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("session_id", sa.String(), sa.ForeignKey("sessions.id"), nullable=False, unique=True),
        sa.Column("beginner_friendly", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("minimal_math", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("include_examples", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("exam_oriented", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("sources_pref", sources_pref_enum, nullable=False),
        sa.Column("max_sources", sa.Integer(), nullable=False),
        sa.Column("chunk_size", sa.Integer(), nullable=False),
        sa.Column("output_verbosity", output_verbosity_enum, nullable=False),
    )

    op.create_table(
        "papers",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("project_id", sa.String(), sa.ForeignKey("projects.id"), nullable=False),
        sa.Column("session_id", sa.String(), sa.ForeignKey("sessions.id"), nullable=False),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column("authors", sa.Text(), nullable=False),
        sa.Column("abstract", sa.Text(), nullable=True),
        sa.Column("year", sa.Integer(), nullable=True),
        sa.Column("venue", sa.Text(), nullable=True),
        sa.Column("url", sa.Text(), nullable=False),
        sa.Column("pdf_url", sa.Text(), nullable=True),
        sa.Column("source", paper_source_enum, nullable=False),
        sa.Column("citations_count", sa.Integer(), nullable=True),
    )

    op.create_table(
        "notes",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("project_id", sa.String(), sa.ForeignKey("projects.id"), nullable=False),
        sa.Column("session_id", sa.String(), sa.ForeignKey("sessions.id"), nullable=False),
        sa.Column("content_markdown", sa.Text(), nullable=False),
    )

    op.create_table(
        "citations",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("note_id", sa.String(), sa.ForeignKey("notes.id"), nullable=False),
        sa.Column("paper_id", sa.String(), sa.ForeignKey("papers.id"), nullable=False),
        sa.Column("used_in_section", sa.String(), nullable=False),
        sa.Column("note_anchor", sa.String(), nullable=False),
    )

    op.create_table(
        "log_events",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("session_id", sa.String(), sa.ForeignKey("sessions.id"), nullable=False),
        sa.Column("timestamp", sa.DateTime(), nullable=False),
        sa.Column("step", sa.String(), nullable=False),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("level", log_level_enum, nullable=False),
    )


def downgrade() -> None:
    op.drop_table("log_events")
    op.drop_table("citations")
    op.drop_table("notes")
    op.drop_table("papers")
    op.drop_table("preferences")
    op.drop_table("sessions")
    op.drop_table("projects")

    log_level_enum.drop(op.get_bind(), checkfirst=True)
    paper_source_enum.drop(op.get_bind(), checkfirst=True)
    output_verbosity_enum.drop(op.get_bind(), checkfirst=True)
    sources_pref_enum.drop(op.get_bind(), checkfirst=True)
    session_status_enum.drop(op.get_bind(), checkfirst=True)
    project_status_enum.drop(op.get_bind(), checkfirst=True)
    depth_level_enum.drop(op.get_bind(), checkfirst=True)
    output_type_enum.drop(op.get_bind(), checkfirst=True)
