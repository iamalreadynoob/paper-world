"""Search arXiv, get arXiv metadata and download arXiv PDF files.

A result is a dict with the keys ``arxiv_id``, ``title``, ``authors``,
``year``, ``abstract``, ``source_url`` and ``pdf_url``. The arXiv API gives
Atom XML. The module waits at least ``MIN_INTERVAL`` seconds between two
requests, as the arXiv API rules ask.
"""

from __future__ import annotations

import re
import time
import xml.etree.ElementTree as ET
from pathlib import Path

import httpx

from paperworld.errors import PaperWorldError

API_URL: str = "https://export.arxiv.org/api/query"
PDF_URL: str = "https://arxiv.org/pdf/{id}"
ABS_URL: str = "https://arxiv.org/abs/{id}"
MIN_INTERVAL: float = 3.0
TIMEOUT: float = 60.0
USER_AGENT: str = "paperworld/0.1"
FIELD_PREFIXES: tuple[str, ...] = ("ti:", "abs:", "au:", "cat:", "all:", "co:", "jr:")
ATOM: dict[str, str] = {"atom": "http://www.w3.org/2005/Atom"}

_last_request: float = 0.0


def normalize_id(raw: str) -> str:
    """Return the arXiv id of a reference, without the version.

    Args:
        raw: arXiv id, ``arXiv:`` id, or arXiv address.

    Returns:
        The bare arXiv id.

    >>> normalize_id("https://arxiv.org/abs/2401.12345v2")
    '2401.12345'
    >>> normalize_id("arXiv:hep-th/9901001")
    'hep-th/9901001'
    """
    value = raw.strip()
    value = re.sub(r"^arxiv:", "", value, flags=re.IGNORECASE)
    value = re.sub(r"^.*?/(abs|pdf)/", "", value)
    value = re.sub(r"\.pdf$", "", value)
    return re.sub(r"v\d+$", "", value)


def paper_id(arxiv_id: str) -> str:
    """Return the project paper id of an arXiv id.

    Args:
        arxiv_id: arXiv id without version.

    >>> paper_id("hep-th/9901001")
    'arxiv-hep-th_9901001'
    """
    return "arxiv-" + arxiv_id.replace("/", "_")


def build_query(text: str, category: str | None = None, since: int | None = None) -> str:
    """Make an arXiv query from a text, a category and a start year.

    Args:
        text: Plain text, or a query in arXiv syntax.
        category: arXiv category, for example ``cs.LG``.
        since: First year of the results.

    Returns:
        The query in arXiv syntax.

    >>> build_query("graph rag", "cs.CL", 2023)
    'all:graph AND all:rag AND cat:cs.CL AND submittedDate:[202301010000 TO 299912312359]'
    """
    if any(prefix in text for prefix in FIELD_PREFIXES):
        query = f"({text})"
    else:
        query = " AND ".join(f"all:{word}" for word in text.split())
    if category:
        query += f" AND cat:{category}"
    if since is not None:
        query += f" AND submittedDate:[{since}01010000 TO 299912312359]"
    return query


def search(query: str, max_results: int) -> list[dict]:
    """Search arXiv and return the results.

    Args:
        query: Query in arXiv syntax.
        max_results: Largest number of results.

    Returns:
        The results, in order of relevance.
    """
    response = _request(
        API_URL,
        {
            "search_query": query,
            "start": 0,
            "max_results": max_results,
            "sortBy": "relevance",
        },
    )
    return parse_feed(response.text)


def fetch(arxiv_id: str) -> dict:
    """Return the metadata of one arXiv paper.

    Args:
        arxiv_id: arXiv id without version.

    Raises:
        PaperWorldError: arXiv has no paper with the id.
    """
    results = parse_feed(_request(API_URL, {"id_list": arxiv_id}).text)
    if not results:
        raise PaperWorldError(f"arXiv has no paper {arxiv_id}.")
    return results[0]


def parse_feed(xml_text: str) -> list[dict]:
    """Read the results from an Atom feed.

    Args:
        xml_text: Atom XML of the arXiv API.

    Returns:
        One result for each entry, without duplicate ids.
    """
    root = ET.fromstring(xml_text)
    results: list[dict] = []
    seen: set[str] = set()
    for entry in root.findall("atom:entry", ATOM):
        raw_id = entry.findtext("atom:id", default="", namespaces=ATOM)
        if not raw_id or "/abs/" not in raw_id:
            continue
        arxiv_id = normalize_id(raw_id)
        if arxiv_id in seen:
            continue
        seen.add(arxiv_id)
        title = " ".join(entry.findtext("atom:title", default="", namespaces=ATOM).split())
        abstract = " ".join(entry.findtext("atom:summary", default="", namespaces=ATOM).split())
        authors = [
            " ".join((author.findtext("atom:name", default="", namespaces=ATOM)).split())
            for author in entry.findall("atom:author", ATOM)
        ]
        published = entry.findtext("atom:published", default="", namespaces=ATOM)
        year = int(published[:4]) if published[:4].isdigit() else None
        pdf_url = ""
        for link in entry.findall("atom:link", ATOM):
            if link.get("title") == "pdf":
                pdf_url = link.get("href", "")
        results.append(
            {
                "arxiv_id": arxiv_id,
                "title": title,
                "authors": authors,
                "year": year,
                "abstract": abstract,
                "source_url": ABS_URL.format(id=arxiv_id),
                "pdf_url": pdf_url or PDF_URL.format(id=arxiv_id),
            }
        )
    return results


def download(arxiv_id: str, dest: Path) -> None:
    """Download the PDF file of one arXiv paper.

    Args:
        arxiv_id: arXiv id without version.
        dest: Path of the PDF file to write.

    Raises:
        PaperWorldError: The answer is not a PDF file.
    """
    response = _request(PDF_URL.format(id=arxiv_id))
    if not response.content.startswith(b"%PDF"):
        raise PaperWorldError(f"arXiv did not give a PDF file for {arxiv_id}.")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(response.content)


def _request(url: str, params: dict | None = None) -> httpx.Response:
    global _last_request
    wait = 3.0
    last_error: Exception | None = None
    for attempt in range(3):
        delay = MIN_INTERVAL - (time.monotonic() - _last_request)
        if delay > 0:
            time.sleep(delay)
        try:
            response = httpx.get(
                url,
                params=params,
                headers={"User-Agent": USER_AGENT},
                timeout=TIMEOUT,
                follow_redirects=True,
            )
            _last_request = time.monotonic()
            response.raise_for_status()
            return response
        except httpx.HTTPError as error:
            _last_request = time.monotonic()
            last_error = error
            if attempt < 2:
                time.sleep(wait)
                wait *= 2
    raise PaperWorldError(f"arXiv request failed: {last_error}")
