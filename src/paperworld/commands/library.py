"""The ``/search``, ``/download``, ``/add`` and ``/papers`` commands.

``/search`` keeps its results as numbered candidates; ``/download`` uses
these numbers, or ``all`` for all candidates. ``/papers`` shows each paper,
its PDF status and the state of its documents.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import TYPE_CHECKING

from paperworld.commands.documents import artifact_state
from paperworld.errors import PaperWorldError, UsageError
from paperworld.sources import arxiv, resolve
from paperworld.textui import format_table

if TYPE_CHECKING:
    from paperworld.context import Context
    from paperworld.projects import Project


def parse_options(args: list[str], names: list[str]) -> tuple[dict[str, str], list[str]]:
    """Split command arguments into ``--name value`` options and other words.

    Args:
        args: Command arguments.
        names: Option names without ``--``.

    Returns:
        The option values by name, and the other words.

    Raises:
        UsageError: An option has no value, or is not known.

    >>> parse_options(["Q1", "--max", "5"], ["max"])
    ({'max': '5'}, ['Q1'])
    """
    options: dict[str, str] = {}
    words: list[str] = []
    index = 0
    while index < len(args):
        arg = args[index]
        if arg.startswith("--") and arg[2:] in names:
            if index + 1 >= len(args):
                raise UsageError(f"Give a value after {arg}.")
            options[arg[2:]] = args[index + 1]
            index += 2
            continue
        if arg.startswith("--"):
            known = ", ".join(f"--{name}" for name in names) or "none"
            raise UsageError(f"Unknown option {arg}. Known options: {known}.")
        words.append(arg)
        index += 1
    return options, words


def select_papers(project: Project, spec: str) -> list[dict]:
    """Find papers by ``all``, by numbers from ``/papers`` or by ids.

    Args:
        project: Open project.
        spec: ``all``, or numbers and ids separated by commas.

    Returns:
        The selected papers.

    Raises:
        UsageError: A number or an id is not known.
    """
    papers = project.store.list_papers()
    if spec == "all":
        return papers
    selected = []
    for part in (p.strip() for p in spec.split(",")):
        if not part:
            continue
        if part.isdigit():
            index = int(part)
            if not 1 <= index <= len(papers):
                raise UsageError(f"No paper number {part}. Type /papers to see the papers.")
            selected.append(papers[index - 1])
        else:
            paper = project.store.get_paper(part)
            if paper is None:
                raise UsageError(f"No paper {part}. Type /papers to see the papers.")
            selected.append(paper)
    return selected


def search(ctx: Context, args: list[str]) -> None:
    """Run the ``/search`` command.

    Args:
        ctx: Command context.
        args: ``Qn`` or a text, and the options ``--max``, ``--category``, ``--since``.
    """
    from paperworld.commands.query import load_queries

    project = ctx.require_project()
    options, words = parse_options(args, ["max", "category", "since"])
    if not words:
        raise UsageError("Give a query id or a text: /search Q1, /search graph neural networks")
    max_text = options.get("max") or str(ctx.settings.get_int("search.max_results"))
    since_text = options.get("since")
    if not max_text.isdigit() or int(max_text) < 1:
        raise UsageError("--max must be a whole number more than 0.")
    if since_text is not None and not re.fullmatch(r"\d{4}", since_text):
        raise UsageError("--since must be a year, for example 2023.")
    category = options.get("category", ctx.settings.get("search.category") or "") or None

    if len(words) == 1 and re.fullmatch(r"[Qq]\d+", words[0]):
        queries = load_queries(project)
        if queries is None:
            raise UsageError("No QUERIES.md yet. Run /query create first.")
        found = [q for q in queries["queries"] if q["id"] == words[0].upper()]
        if not found:
            raise UsageError(f"No query {words[0].upper()} in QUERIES.md.")
        text = found[0]["arxiv_query"]
    else:
        text = " ".join(words)
    query = arxiv.build_query(text, category, int(since_text) if since_text else None)
    ctx.write(f"Searching arXiv: {query}")
    results = arxiv.search(query, int(max_text))
    project.store.replace_candidates(results)
    if not results:
        ctx.write("No results.")
        return
    rows = []
    for number, item in enumerate(results, start=1):
        have = project.store.get_paper(arxiv.paper_id(item["arxiv_id"])) is not None
        rows.append(
            [
                str(number),
                item["arxiv_id"],
                str(item["year"] or ""),
                ("* " if have else "") + item["title"],
            ]
        )
    ctx.write(format_table(["#", "arXiv id", "Year", "Title"], rows))
    ctx.write("* = in the project already. Download with /download 1,3,5 or /download all")


def download(ctx: Context, args: list[str]) -> None:
    """Run the ``/download`` command.

    Args:
        ctx: Command context.
        args: ``all``, or candidate numbers separated by commas or spaces.
    """
    project = ctx.require_project()
    candidates = project.store.list_candidates()
    if not candidates:
        raise UsageError("No search results. Run /search first.")
    numbers = [part for part in re.split(r"[,\s]+", " ".join(args)) if part]
    if not numbers:
        raise UsageError("Give candidate numbers or all: /download 1,3,5, /download all")
    if [part.lower() for part in numbers] == ["all"]:
        numbers = [str(number) for number in range(1, len(candidates) + 1)]
    for part in numbers:
        if not part.isdigit() or not 1 <= int(part) <= len(candidates):
            raise UsageError(f"No candidate number {part}. The numbers are 1 to {len(candidates)}.")
    for part in numbers:
        candidate = candidates[int(part) - 1]
        pid = arxiv.paper_id(candidate["arxiv_id"])
        if project.store.get_paper(pid) is not None:
            ctx.write(f"{pid}: in the project already.")
            continue
        try:
            paper = resolve.add_arxiv(project, candidate["arxiv_id"], candidate)
        except PaperWorldError as error:
            ctx.write(f"{pid}: {error}")
            continue
        ctx.write(f"{paper['id']}: {paper['status']}  {paper['title']}")


def add(ctx: Context, args: list[str]) -> None:
    """Run the ``/add`` command.

    Args:
        ctx: Command context.
        args: Reference and the options ``--kind`` and ``--to``.
    """
    project = ctx.require_project()
    options, words = parse_options(args, ["kind", "to"])
    if len(words) != 1:
        raise UsageError("Give one reference: /add <pdf | arXiv id | DOI | URL> [--kind K]")
    if "to" in options:
        paper = resolve.attach_pdf(project, options["to"], Path(words[0]).expanduser())
    else:
        paper = resolve.add_reference(project, words[0], options.get("kind"))
    ctx.write(f"{paper['id']}: {paper['status']}  {paper['title']}")
    if paper["status"] == "needs-pdf":
        ctx.write(f"No PDF found. Attach one with /add <file.pdf> --to {paper['id']}")


def papers(ctx: Context, args: list[str]) -> None:
    """Run the ``/papers`` command.

    Args:
        ctx: Command context.
        args: Not used.
    """
    from paperworld.commands import evaluate, extract

    project = ctx.require_project()
    items = project.store.list_papers()
    if not items:
        ctx.write("No papers yet. Use /search and /download, or /add.")
        return
    rows = []
    for number, paper in enumerate(items, start=1):
        pid = paper["id"]
        summary = artifact_state(
            project, extract.summary_path(project, pid), extract.input_hash(project, pid)
        )
        state = artifact_state(
            project, evaluate.evaluation_path(project, pid), evaluate.input_hash(project, pid)
        )
        if state == "ok":
            try:
                found = evaluate.load_evaluation(project, pid)
                state = found["verdict"] if found else state
            except PaperWorldError:
                state = "invalid"
        rows.append([str(number), pid, paper["status"], summary, state, paper["title"]])
    ctx.write(format_table(["#", "Id", "PDF", "Summary", "Evaluation", "Title"], rows))
