# Domain Model (Phase 2)

## Core Entities

### Project
- id
- title
- description
- output_type: notes | blog | both
- depth: beginner | intermediate | advanced
- status: draft | in_progress | completed | failed
- created_at
- updated_at

### Session
- id
- project_id
- run_label
- status: queued | running | completed | failed | partial
- started_at
- finished_at
- preferences

### Preferences
- beginner_friendly: bool
- minimal_math: bool
- include_examples: bool
- exam_oriented: bool
- sources_pref: papers | blogs | academic_only
- max_sources
- chunk_size
- output_verbosity: low | medium | high

### Paper
- id
- project_id
- session_id
- title
- authors
- abstract
- year
- venue
- url
- pdf_url
- source: arxiv | semantic_scholar
- citations_count

### Chunk
- id
- paper_id
- session_id
- text
- embedding_id
- index_version

### Note
- id
- project_id
- session_id
- content_markdown
- citations

### SourceUse
- id
- session_id
- paper_id
- used_in_section
- note_anchor

### LogEvent
- id
- session_id
- timestamp
- step
- message
- level: info | warn | error

## Relationships
- Project 1..* Session
- Session 1..* Paper
- Paper 1..* Chunk
- Session 1..* LogEvent
- Session 1..* Note
- Session 1..* SourceUse

## Screens to Entities
- Home / Project List -> Project
- Create Project -> Project + Preferences
- Clarification -> Preferences (Session)
- Agent in Action -> Session + LogEvent
- Research Canvas -> Note + Paper + SourceUse + LogEvent
- Session History -> Session
- Settings -> Preferences (default)
