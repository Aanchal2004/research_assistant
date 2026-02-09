from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from typing import Any
from urllib.parse import quote
from urllib.request import urlopen


def _strip_ns(tag: str) -> str:
    return re.sub(r"\{.*\}", "", tag)


def search_arxiv(query: str, max_results: int = 8) -> list[dict[str, Any]]:
    url = (
        "http://export.arxiv.org/api/query?"
        f"search_query=all:{quote(query)}&start=0&max_results={max_results}"
    )
    with urlopen(url, timeout=30) as resp:
        xml_data = resp.read().decode("utf-8")

    root = ET.fromstring(xml_data)
    papers: list[dict[str, Any]] = []
    for entry in root.findall("{http://www.w3.org/2005/Atom}entry"):
        data: dict[str, Any] = {"source": "arxiv"}
        for child in entry:
            tag = _strip_ns(child.tag)
            if tag == "id":
                data["url"] = child.text
                data["id"] = child.text.rsplit("/", 1)[-1]
            elif tag == "title":
                data["title"] = (child.text or "").strip().replace("\n", " ")
            elif tag == "summary":
                data["abstract"] = (child.text or "").strip().replace("\n", " ")
            elif tag == "published":
                data["year"] = int(child.text[:4]) if child.text else None
            elif tag == "author":
                name_el = child.find("{http://www.w3.org/2005/Atom}name")
                if name_el is not None and name_el.text:
                    data.setdefault("authors", []).append(name_el.text)
            elif tag == "link":
                if child.attrib.get("type") == "application/pdf":
                    data["pdf_url"] = child.attrib.get("href")
        papers.append(data)
    return papers
