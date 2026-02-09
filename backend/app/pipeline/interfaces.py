from __future__ import annotations

from typing import Protocol

from .types import PipelineState


class TopicNormalizer(Protocol):
    def __call__(self, state: PipelineState) -> None:
        ...


class SourceRetriever(Protocol):
    def __call__(self, state: PipelineState) -> None:
        ...


class PdfIngestor(Protocol):
    def __call__(self, state: PipelineState) -> None:
        ...


class ChunkEmbedder(Protocol):
    def __call__(self, state: PipelineState) -> None:
        ...


class Summarizer(Protocol):
    def __call__(self, state: PipelineState) -> None:
        ...


class Verifier(Protocol):
    def __call__(self, state: PipelineState) -> None:
        ...


class NotesWriter(Protocol):
    def __call__(self, state: PipelineState) -> None:
        ...


class Persister(Protocol):
    def __call__(self, state: PipelineState) -> None:
        ...
