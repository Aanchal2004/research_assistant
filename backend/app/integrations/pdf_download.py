from __future__ import annotations

from pathlib import Path
from typing import Iterable
from urllib.error import HTTPError, URLError
from urllib.request import urlopen


class DownloadError(RuntimeError):
    pass


def download_pdf(url: str, dest: Path) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        with urlopen(url, timeout=60) as resp:
            data = resp.read()
    except (HTTPError, URLError) as exc:
        raise DownloadError(str(exc)) from exc

    dest.write_bytes(data)
    return dest


def ensure_pdfs(papers: Iterable[dict], pdf_dir: Path) -> None:
    for paper in papers:
        pdf_url = paper.get("pdf_url")
        paper_id = paper.get("id")
        if not pdf_url or not paper_id:
            continue
        dest = pdf_dir / f"{paper_id}.pdf"
        if dest.exists():
            paper["pdf_path"] = str(dest)
            continue
        try:
            download_pdf(pdf_url, dest)
        except DownloadError as exc:
            paper["pdf_error"] = str(exc)
            continue
        paper["pdf_path"] = str(dest)
