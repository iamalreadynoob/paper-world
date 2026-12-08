"""Get the text of a PDF file.

The model endpoint gets text, not PDF files. Thus the code changes each PDF
file into text first.
"""

from __future__ import annotations

from pathlib import Path

from paperworld.errors import PaperWorldError


def pdf_to_text(path: Path, max_chars: int) -> str:
    """Return the text of all pages of a PDF file, cut to a length.

    Args:
        path: PDF file.
        max_chars: Largest number of characters to return.

    Returns:
        The page texts with an empty line between them.

    Raises:
        PaperWorldError: The PDF file has no text layer.
    """
    import pymupdf

    with pymupdf.open(path) as document:
        pages = [page.get_text().strip() for page in document]
    text = "\n\n".join(page for page in pages if page)
    if not text:
        raise PaperWorldError(f"{path.name} has no text layer (a scanned PDF?).")
    if len(text) > max_chars:
        text = text[:max_chars] + f"\n\n[Text cut at {max_chars} characters.]"
    return text


def pdf_title(path: Path) -> str | None:
    """Return the title in the metadata of a PDF file, or None.

    Args:
        path: PDF file.
    """
    try:
        import pymupdf

        with pymupdf.open(path) as document:
            title = (document.metadata or {}).get("title") or ""
    except Exception:
        return None
    return title.strip() or None
