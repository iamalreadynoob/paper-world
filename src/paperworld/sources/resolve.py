"""Find the kind of a reference and add the paper to the project.

The kinds are ``pdf`` (a local file), ``arxiv`` (an arXiv id or address),
``doi`` and ``url``. A paper id starts with its kind. A paper gets the status
``ready`` when its PDF file is in the project, and ``needs-pdf`` when not.
"""

from __future__ import annotations

import re
import shutil
from pathlib import Path
from typing import TYPE_CHECKING

import httpx

from paperworld.errors import UsageError
from paperworld.pdftext import pdf_title
from paperworld.sources import arxiv

if TYPE_CHECKING:
    from paperworld.projects import Project

KINDS: tuple[str, ...] = ("pdf", "arxiv", "doi", "url")
ARXIV_ID: re.Pattern[str] = re.compile(
    r"^(arxiv:)?(\d{4}\.\d{4,5}|[a-z-]+(\.[A-Z]{2})?/\d{7})(v\d+)?$", re.IGNORECASE
)
ARXIV_URL: re.Pattern[str] = re.compile(r"^https?://(www\.|export\.)?arxiv\.org/(abs|pdf)/")
DOI: re.Pattern[str] = re.compile(r"^(https?://(dx\.)?doi\.org/)?10\.\d{4,9}/\S+$", re.IGNORECASE)
ARXIV_DOI_PREFIX: str = "10.48550/arxiv."
PDF_NAME: str = "paper.pdf"


def detect_kind(ref: str) -> str:
    """Return the kind of a reference.

    Args:
        ref: Reference from the user.

    Raises:
        UsageError: The kind is not known.

    >>> detect_kind("2401.12345"), detect_kind("10.1145/3292500.3330701")
    ('arxiv', 'doi')
    """
    if ref.lower().endswith(".pdf") and Path(ref).expanduser().is_file():
        return "pdf"
    if ARXIV_ID.match(ref) or ARXIV_URL.match(ref):
        return "arxiv"
    if DOI.match(ref):
        return "doi"
    if ref.startswith(("http://", "https://")):
        return "url"
    raise UsageError(f"Cannot tell the kind of {ref!r}. Give --kind pdf|arxiv|doi|url.")


def slug(text: str, limit: int = 60) -> str:
    """Make a short id part from a text.

    Args:
        text: Text to change.
        limit: Largest number of characters.

    >>> slug("10.1145/3292500.3330701")
    '10.1145-3292500.3330701'
    """
    value = re.sub(r"[^A-Za-z0-9._]+", "-", text).strip("-.")
    return value[:limit].strip("-.").lower()


def download_pdf(url: str, dest: Path) -> bool:
    """Download a PDF file from an address, if the address gives a PDF file.

    Args:
        url: Address of the file.
        dest: Path of the PDF file to write.

    Returns:
        True when the file was written.
    """
    try:
        response = httpx.get(
            url,
            headers={"User-Agent": arxiv.USER_AGENT},
            timeout=arxiv.TIMEOUT,
            follow_redirects=True,
        )
    except httpx.HTTPError:
        return False
    if response.status_code >= 400 or not response.content.startswith(b"%PDF"):
        return False
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(response.content)
    return True


def add_arxiv(project: Project, arxiv_id: str, meta: dict | None = None) -> dict:
    """Add an arXiv paper to the project and download its PDF file.

    Args:
        project: Open project.
        arxiv_id: arXiv id without version.
        meta: Search result with the metadata, or None to get the metadata from arXiv.

    Returns:
        The new paper.

    Raises:
        UsageError: The project has the paper already.
    """
    pid = arxiv.paper_id(arxiv_id)
    if project.store.get_paper(pid) is not None:
        raise UsageError(f"The project has {pid} already.")
    if meta is None:
        meta = arxiv.fetch(arxiv_id)
    arxiv.download(arxiv_id, project.paper_dir(pid) / PDF_NAME)
    paper = {
        "id": pid,
        "kind": "arxiv",
        "ref": arxiv_id,
        "title": meta.get("title", ""),
        "authors": meta.get("authors", []),
        "year": meta.get("year"),
        "abstract": meta.get("abstract", ""),
        "source_url": meta.get("source_url", ""),
        "pdf_url": meta.get("pdf_url", ""),
        "status": "ready",
    }
    project.store.add_paper(paper)
    return project.store.get_paper(pid) or paper


def add_reference(project: Project, ref: str, kind: str | None = None) -> dict:
    """Add a paper from a reference of any kind.

    Args:
        project: Open project.
        ref: Reference from the user.
        kind: Kind from ``--kind``, or None to find the kind.

    Returns:
        The new paper.

    Raises:
        UsageError: The kind is not known, the file does not exist, or the
            project has the paper already.
    """
    if kind is None:
        kind = detect_kind(ref)
    elif kind not in KINDS:
        raise UsageError(f"Unknown kind {kind!r}. Use one of: {', '.join(KINDS)}.")

    if kind == "arxiv":
        return add_arxiv(project, arxiv.normalize_id(ref))

    source_url = ""
    pdf_file: Path | None = None
    if kind == "doi":
        doi = re.sub(r"^https?://(dx\.)?doi\.org/", "", ref.strip(), flags=re.IGNORECASE)
        if doi.lower().startswith(ARXIV_DOI_PREFIX):
            return add_arxiv(project, doi[len(ARXIV_DOI_PREFIX) :])
        pid = "doi-" + slug(doi)
        source_url = "https://doi.org/" + doi
    elif kind == "url":
        pid = "url-" + slug(re.sub(r"^https?://", "", ref))
        source_url = ref
    else:
        pdf_file = Path(ref).expanduser()
        if not pdf_file.is_file():
            raise UsageError(f"No file {ref}.")
        pid = "pdf-" + slug(pdf_file.stem)

    if project.store.get_paper(pid) is not None:
        raise UsageError(f"The project has {pid} already.")
    dest = project.paper_dir(pid) / PDF_NAME
    title = ""
    if pdf_file is not None:
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(pdf_file, dest)
        title = pdf_title(dest) or pdf_file.stem
    else:
        download_pdf(source_url, dest)
    paper = {
        "id": pid,
        "kind": kind,
        "ref": ref,
        "title": title,
        "source_url": source_url,
        "pdf_url": source_url if dest.is_file() else "",
        "status": "ready" if dest.is_file() else "needs-pdf",
    }
    project.store.add_paper(paper)
    return project.store.get_paper(pid) or paper


def attach_pdf(project: Project, paper_id: str, pdf_path: Path) -> dict:
    """Copy a local PDF file to a paper that has no PDF file.

    Args:
        project: Open project.
        paper_id: Id of a paper in the project.
        pdf_path: Local PDF file.

    Returns:
        The changed paper.

    Raises:
        UsageError: The paper or the file does not exist.
    """
    if project.store.get_paper(paper_id) is None:
        raise UsageError(f"No paper {paper_id}. Type /papers to see the papers.")
    if not pdf_path.is_file():
        raise UsageError(f"No file {pdf_path}.")
    dest = project.paper_dir(paper_id) / PDF_NAME
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(pdf_path, dest)
    project.store.update_paper(paper_id, status="ready")
    return project.store.get_paper(paper_id)  # type: ignore[return-value]
