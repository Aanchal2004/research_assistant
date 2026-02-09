from __future__ import annotations

from dataclasses import dataclass

from .interfaces import (
    ChunkEmbedder,
    NotesWriter,
    PdfIngestor,
    Persister,
    SourceRetriever,
    Summarizer,
    TopicNormalizer,
    Verifier,
)
from .tracking import PipelineLogger, StepTracker
from .types import PipelineError, PipelineState, StepName


@dataclass
class PipelineServices:
    normalizer: TopicNormalizer
    retriever: SourceRetriever
    ingestor: PdfIngestor
    embedder: ChunkEmbedder
    summarizer: Summarizer
    verifier: Verifier
    notes_writer: NotesWriter
    persister: Persister


class PipelineRunner:
    def __init__(self, services: PipelineServices) -> None:
        self.services = services

    def run(self, state: PipelineState) -> PipelineState:
        tracker = StepTracker(state)
        logger = PipelineLogger()

        self._run_step(tracker, logger, StepName.NORMALIZE_TOPIC, self.services.normalizer, state)
        self._run_step(tracker, logger, StepName.RETRIEVE_SOURCES, self.services.retriever, state)
        self._run_step(tracker, logger, StepName.INGEST_PDFS, self.services.ingestor, state)
        self._run_step(tracker, logger, StepName.CHUNK_EMBED, self.services.embedder, state)
        self._run_step(tracker, logger, StepName.SUMMARIZE, self.services.summarizer, state)
        self._run_step(tracker, logger, StepName.VERIFY, self.services.verifier, state)
        self._run_step(tracker, logger, StepName.GENERATE_NOTES, self.services.notes_writer, state)
        self._run_step(tracker, logger, StepName.PERSIST, self.services.persister, state)

        return state

    def _run_step(self, tracker: StepTracker, logger: PipelineLogger, name: StepName, fn, state: PipelineState) -> None:
        tracker.start(name)
        logger.log(name, "started")
        try:
            fn(state)
        except Exception as exc:
            tracker.fail(name, str(exc))
            logger.log(name, "failed")
            raise PipelineError(f"step {name.value} failed") from exc
        else:
            tracker.complete(name)
            logger.log(name, "completed")
