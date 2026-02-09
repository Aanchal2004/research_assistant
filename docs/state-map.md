# App Layout + State Map

## Permanent Layout
- Sidebar: Projects, Sessions, Settings
- Main workspace: state-based content area

## UI States (MVP)
1. Home / Project List
   - Purpose: Organize and access research projects at a glance.
   - Primary UI elements:
     - Title: Research Projects
     - + New Project button
     - Project cards (title, subtitle, status, last updated)
   - Primary action: Open a project or create a new one.

2. Create Project
   - Purpose: Capture intent without prompts or chat.
   - Primary UI elements:
     - Topic input
     - Optional description
     - Output type selector (Notes / Blog / Both)
     - Depth selector (Beginner / Intermediate / Advanced)
     - Create Project button
   - Primary action: Create project and start session.

3. Clarification
   - Purpose: Let the agent confirm assumptions before acting.
   - Primary UI elements:
     - Title: “Before I start, I need a bit of clarity.”
     - Checkboxes (Beginner-friendly, Minimal math, Include examples, Exam-oriented)
     - Source preferences
     - Start Research button
   - Primary action: Confirm preferences and begin pipeline.

4. Agent in Action
   - Purpose: Provide transparent progress with no chat UI.
   - Primary UI elements:
     - Title: Agent Progress
     - Vertical checklist with step statuses
     - Optional expand for step details
   - Primary action: Monitor progress.

5. Research Canvas
   - Purpose: Primary workspace for outputs and source traceability.
   - Primary UI elements:
     - Project title
     - Tabs: Notes, Blog, Sources, Agent Logs
     - Large document area
   - Primary action: Read, edit, and export outputs.

6. Session History
   - Purpose: Reproducibility and run comparison.
   - Primary UI elements:
     - Session list (Run #, label, timestamp)
     - Click to load a session output
   - Primary action: Open a prior session.

7. Settings
   - Purpose: Control without clutter.
   - Primary UI elements:
     - Model: Gemini
     - Max sources
     - Chunk size
     - Output verbosity
   - Primary action: Update defaults.

## Global UX Principles
- Calm, structured, transparent
- Non-chatty, research-first
- Text-first, minimal iconography

## State Transitions (MVP)
1. Home / Project List -> Create Project
   - Trigger: Click `+ New Project`
2. Home / Project List -> Research Canvas
   - Trigger: Click a project card
3. Create Project -> Clarification
   - Trigger: Click `Create Project`
4. Clarification -> Agent in Action
   - Trigger: Click `Start Research`
5. Agent in Action -> Research Canvas
   - Trigger: Pipeline completes successfully
6. Research Canvas -> Session History
   - Trigger: Click `Sessions` in sidebar
7. Session History -> Research Canvas
   - Trigger: Select a session run
8. Any state -> Settings
   - Trigger: Click `Settings` in sidebar
9. Settings -> Previous State
   - Trigger: Use back navigation or select a sidebar item

## Error and Empty States
1. Home / Project List (empty)
   - Message: “No projects yet.”
   - Action: `+ New Project`
2. Agent in Action (failure)
   - Message: “Some sources failed to process.”
   - Actions: `Retry failed steps`, `Continue with partial results`
3. Research Canvas (partial output)
   - Message: “Some sections are missing due to source errors.”
   - Action: `Regenerate section`

## Interaction Rules (Global)
- No chat UI or chat terminology
- All user input happens via forms, buttons, or toggles
- AI output is document-style content (notes, sources, logs)
- Every step is visible and auditable (progress + logs)
- Default is calm: minimal motion, minimal color

## System Vocabulary
- Project: A research topic container
- Session: A single automated run
- Run: Synonym for session in logs/history
- Research Canvas: The main output workspace
- Notes: Structured, academic summary
- Sources: Source list with usage mapping
- Agent Logs: Timestamped pipeline events
