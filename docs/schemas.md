# Pydantic Schemas (Backend)

## Core Schemas

### Project
- id: str
- title: str
- description: str | null
- output_type: notes | blog | both
- depth: beginner | intermediate | advanced
- status: draft | in_progress | completed | failed
- created_at: datetime
- updated_at: datetime

### Session
- id: str
- project_id: str
- run_label: str
- status: queued | running | completed | failed | partial
- started_at: datetime | null
- finished_at: datetime | null
- preferences: Preferences

### Preferences
- beginner_friendly: bool
- minimal_math: bool
- include_examples: bool
- exam_oriented: bool
- sources_pref: papers | blogs | academic_only
- max_sources: int
- chunk_size: int
- output_verbosity: low | medium | high

### Paper
- id: str
- project_id: str
- session_id: str
- title: str
- authors: list[str]
- abstract: str | null
- year: int | null
- venue: str | null
- url: str
- pdf_url: str | null
- source: arxiv | semantic_scholar
- citations_count: int | null

### Chunk
- id: str
- paper_id: str
- session_id: str
- text: str
- embedding_id: str
- index_version: str

### Note
- id: str
- project_id: str
- session_id: str
- content_markdown: str
- citations: list[Citation]

### Citation
- id: str
- paper_id: str
- used_in_section: str
- note_anchor: str

### LogEvent
- id: str
- session_id: str
- timestamp: datetime
- step: str
- message: str
- level: info | warn | error

## API DTOs

### CreateProjectRequest
- title: str
- description: str | null
- output_type: notes | blog | both
- depth: beginner | intermediate | advanced

### CreateProjectResponse
- project: Project
- session: Session

### SessionStatusResponse
- session_id: str
- status: queued | running | completed | failed | partial
- steps: list[StepStatus]

### StepStatus
- step: str
- status: pending | running | completed | failed
- started_at: datetime | null
- finished_at: datetime | null

### NotesResponse
- session_id: str
- content_markdown: str
- citations: list[Citation]

### SourcesResponse
- session_id: str
- papers: list[Paper]
