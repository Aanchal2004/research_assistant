# High-Level Pipeline Design (Phase 3)

## Purpose
Define the agent pipeline at a systems level before implementation. Focus on clarity, transparency, and step boundaries.

## Inputs
- Project: title, description, output_type, depth
- Session preferences: clarification toggles + source preferences

## Outputs
- Notes (markdown)
- Sources list with usage mapping
- Agent logs (timestamped events)
- Session status + step states

## Pipeline Stages (MVP)
1. Normalize Topic
   - Clean user input, derive search query
   - Output: `query` + `filters`
2. Retrieve Sources
   - arXiv search → top N papers
   - Semantic Scholar enrichment
   - Output: list of `Paper`
3. Ingest PDFs
   - Download PDF
   - Extract text
   - Output: raw text per paper
4. Chunk + Embed
   - Chunk text with overlap
   - Embed chunks
   - Store in Chroma
5. Summarize Papers
   - Generate short summary + key points per paper
6. Cross-Verify
   - Compare claims across papers
   - Flag consensus vs disagreement
7. Generate Notes
   - Structured markdown outline
   - Add citations per section
8. Persist + Log
   - Save notes, papers, logs, status

## Step States (UI Alignment)
- Scope clarified
- Retrieved sources
- Summarized content
- Stored memory
- Verifying information
- Writing output

## Failures + Recovery (MVP)
- If a PDF fails: skip and log
- If all PDFs fail: session = failed
- If summary fails: mark partial and continue

## Interfaces (to be implemented)
- Retriever: topic -> papers
- Ingestor: paper -> text
- Chunker: text -> chunks
- Embedder: chunks -> vectors
- Summarizer: paper -> summary
- Verifier: summaries -> comparisons
- NotesWriter: verified data -> notes
- Logger: step -> log events
