from __future__ import annotations

from pathlib import Path
from typing import Iterable


class ChromaUnavailable(RuntimeError):
    pass


def get_client(persist_dir: Path):
    try:
        import chromadb
    except Exception as exc:  # pragma: no cover
        raise ChromaUnavailable("chromadb is not installed") from exc

    return chromadb.PersistentClient(path=str(persist_dir))


def get_collection(client, name: str):
    return client.get_or_create_collection(name=name)


def add_embeddings(collection, ids: list[str], embeddings: list[list[float]], documents: list[str], metadatas: list[dict]):
    collection.add(ids=ids, embeddings=embeddings, documents=documents, metadatas=metadatas)


def query_collection(collection, query_embeddings: list[list[float]], n_results: int = 5):
    return collection.query(query_embeddings=query_embeddings, n_results=n_results)
