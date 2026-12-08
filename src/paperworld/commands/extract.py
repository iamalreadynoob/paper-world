"""The ``/extract`` command: make, edit or clear ``SUMMARY.md`` of papers.

``/extract <ids | all>`` makes the summaries that do not exist and skips the
papers with no PDF file. ``/extract <id> edit <request>`` and
``/extract <id> clear`` work on one paper. The summary does not use the idea.
"""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import TYPE_CHECKING

from paperworld.commands.documents import (
    hash_text,
    parse_mode,
    produce,
    read_document,
    write_document,
)
from paperworld.errors import PaperWorldError, UsageError
from paperworld.formats import summary as summary_format
from paperworld.pdftext import pdf_to_text
from paperworld.sources.resolve import PDF_NAME

if TYPE_CHECKING:
    from paperworld.context import Context
    from paperworld.projects import Project


def summary_path(project: Project, paper_id: str) -> Path:
    """Return the path of the ``SUMMARY.md`` of a paper.

    Args:
        project: Open project.
        paper_id: Id of the paper.
    """
    return project.paper_dir(paper_id) / summary_format.FILE_NAME


def load_summary(project: Project, paper_id: str) -> dict | None:
    """Read the ``SUMMARY.md`` of a paper, or return None.

    Args:
        project: Open project.
        paper_id: Id of the paper.
    """
    return read_document(summary_path(project, paper_id), "summary")


def input_hash(project: Project, paper_id: str) -> str | None:
    """Return the hash of the PDF file of a paper, or None.

    Args:
        project: Open project.
        paper_id: Id of the paper.
    """
    pdf = project.paper_dir(paper_id) / PDF_NAME
    if not pdf.is_file():
        return None
    return hash_text(hashlib.sha256(pdf.read_bytes()).hexdigest())


def extract_one(ctx: Context, paper: dict, mode: str, instruction: str | None) -> None:
    """Make, edit or clear the summary of one paper.

    Args:
        ctx: Command context.
        paper: Paper from the store.
        mode: ``create``, ``edit`` or ``clear``.
        instruction: Change request, for ``edit``.
    """
    project = ctx.require_project()
    pid = paper["id"]
    if paper["status"] != "ready":
        raise UsageError(f"{pid} has no PDF file. Attach one with /add <file.pdf> --to {pid}")
    text = pdf_to_text(project.paper_dir(pid) / PDF_NAME, ctx.settings.get_int("extract.max_chars"))
    known = [f"Title: {paper['title'] or '(unknown, read it from the text)'}"]
    if paper.get("authors"):
        known.append("Authors: " + ", ".join(paper["authors"]))
    if paper.get("year"):
        known.append(f"Year: {paper['year']}")
    inputs = "Paper metadata:\n" + "\n".join(known) + f"\n\nPaper text:\n{text}"
    path = summary_path(project, pid)
    ctx.write(f"{pid}: summarizing...")
    data = produce(
        ctx,
        "summary",
        mode,
        path,
        inputs,
        summary_format.check,
        lambda answer: summary_format.merge(answer, paper),
        instruction=instruction,
    )
    write_document(project, "summary", path, data, input_hash(project, pid) or "")
    if not paper["title"]:
        project.store.update_paper(pid, title=data["title"])
    ctx.write(f"{pid}: wrote {project.relative(path)}")


def run(ctx: Context, args: list[str]) -> None:
    """Run the ``/extract`` command.

    Args:
        ctx: Command context.
        args: Paper selection, then the mode words.
    """
    from paperworld.commands.library import select_papers

    project = ctx.require_project()
    if not args:
        raise UsageError(
            "Give the papers: /extract all, /extract 1,2, /extract <id> edit <request>"
        )
    selected = select_papers(project, args[0])
    mode, instruction = parse_mode(args[1:])
    if mode == "create" and instruction:
        raise UsageError("Unknown words after the papers. Use 'edit <request>' or 'clear'.")
    if mode != "create" and len(selected) != 1:
        raise UsageError(f"'{mode}' works on one paper at a time.")
    for paper in selected:
        if mode == "create" and summary_path(project, paper["id"]).exists():
            ctx.write(f"{paper['id']}: has a summary, skipped. Use edit or clear to change it.")
            continue
        try:
            extract_one(ctx, paper, mode, instruction or None)
        except PaperWorldError as error:
            if len(selected) == 1:
                raise
            ctx.write(f"{paper['id']}: Error: {error}")
