"""The ``/extract`` command: make, edit, clear and show ``SUMMARY.md`` of papers.

``/extract <ids | all>`` makes the summaries that do not exist and skips the
papers with no PDF file. ``/extract <id> edit <request>`` and
``/extract <id> clear`` work on one paper. ``/extract <ids | all> show``
shows the summaries as cards. The summary does not use the idea. Each write
updates the metadata of ``SUMMARY.md``; ``/extract <id> clear`` keeps the
time of creation and adds to the tokens.
"""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import TYPE_CHECKING

from paperworld import banner, textui
from paperworld.commands.documents import (
    hash_text,
    make_metadata,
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

TASK: str = "extract"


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
    previous = load_summary(project, pid)
    first_call = project.store.last_llm_call()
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
    old = previous["metadata"] if previous else None
    data["metadata"] = make_metadata(ctx, TASK, old, first_call, summary_format.FORMAT_VERSION)
    write_document(project, "summary", path, data, input_hash(project, pid) or "")
    if not paper["title"]:
        project.store.update_paper(pid, title=data["title"])
    ctx.write(f"{pid}: wrote {project.relative(path)}")


def summary_card(data: dict, width: int, color: bool) -> str:
    """Write summary data as a card for the terminal.

    Args:
        data: Summary data, with ``metadata``.
        width: Width of the card, in characters.
        color: True to add terminal colors.
    """
    meta = data["metadata"]
    authors = ", ".join(data["authors"]) or "Unknown authors"
    header = [
        data["title"],
        f"{authors} · {data['year'] or 'unknown year'}",
        f"{data['paper_id']} · Format v{meta['format_version']} · "
        f"{', '.join(meta['models'])} · {meta['tokens']:,} tokens",
        f"Created {meta['created']} · Updated {meta['updated']}",
    ]

    def bullets(items: list[str]) -> list[tuple[str, str]]:
        return [("• ", item) for item in items] or [("", "None.")]

    techniques: list[tuple[str, str]] = []
    for technique in data["techniques"]:
        techniques.append(("• ", f"{technique['name']}: {technique['how']}"))
        techniques.append(("  ", f"When to use: {technique['when']}"))
    sections = [
        ("TL;DR", [("", data["tldr"])]),
        ("Problem", [("", data["problem"])]),
        ("Method", [("", data["method"])]),
        ("Key results", bullets([f"{r['claim']}: {r['value']}" for r in data["key_results"]])),
        ("Limitations", bullets(data["limitations"])),
        ("Reusable techniques", techniques or [("", "None.")]),
    ]
    footer = f"Source: {data['source']}" if data["source"] else ""
    return textui.format_card(header, sections, footer, width, color)


def run(ctx: Context, args: list[str]) -> None:
    """Run the ``/extract`` command.

    Args:
        ctx: Command context.
        args: Paper selection, then the mode words or ``show``.
    """
    from paperworld.commands.library import select_papers

    project = ctx.require_project()
    if not args:
        raise UsageError(
            "Give the papers: /extract all, /extract 1,2, /extract <id> edit <request>"
        )
    selected = select_papers(project, args[0])
    if len(args) > 1 and args[1] == "show":
        show_summaries(ctx, selected, args[2:])
        return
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


def show_summaries(ctx: Context, papers: list[dict], args: list[str]) -> None:
    """Show the summaries of papers as cards.

    Args:
        ctx: Command context.
        papers: Selected papers.
        args: Words after ``show``.

    Raises:
        UsageError: There are other words, or the one selected paper has no
            summary.
    """
    if args:
        raise UsageError("'show' takes no other words.")
    project = ctx.require_project()
    for paper in papers:
        data = load_summary(project, paper["id"])
        if data is None:
            message = f"{paper['id']} has no summary yet. Make it with /extract {paper['id']}."
            if len(papers) == 1:
                raise UsageError(message)
            ctx.write(message)
            continue
        ctx.write(summary_card(data, textui.card_width(), banner.use_color()))
