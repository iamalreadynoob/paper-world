"""The ``/query`` command: make, edit or clear ``QUERIES.md``.

``/query [<text>]`` makes 10 queries from ``IDEA.md`` and the optional text.
When there is no ``IDEA.md``, the text is required. After ``/query clear``,
no new query is the same as an old query.
"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from paperworld.commands.documents import (
    hash_text,
    parse_mode,
    produce,
    read_document,
    read_text,
    write_document,
)
from paperworld.commands.idea import idea_path, load_idea
from paperworld.errors import UsageError
from paperworld.formats import idea as idea_format
from paperworld.formats import queries as queries_format

if TYPE_CHECKING:
    from paperworld.context import Context
    from paperworld.projects import Project

INPUT_KEY: str = "query.text"


def queries_path(project: Project) -> Path:
    """Return the path of ``QUERIES.md``.

    Args:
        project: Open project.
    """
    return project.path(queries_format.FILE_NAME)


def load_queries(project: Project) -> dict | None:
    """Read ``QUERIES.md``, or return None.

    Args:
        project: Open project.
    """
    return read_document(queries_path(project), "queries")


def input_hash(project: Project) -> str:
    """Return the hash of the inputs of ``QUERIES.md``.

    Args:
        project: Open project.
    """
    return hash_text(read_text(idea_path(project)), project.store.get_input(INPUT_KEY) or "")


def run(ctx: Context, args: list[str]) -> None:
    """Run the ``/query`` command.

    Args:
        ctx: Command context.
        args: Command arguments: an optional text, or ``edit <request>``, or ``clear``.
    """
    project = ctx.require_project()
    mode, text = parse_mode(args)
    idea = load_idea(project)
    if mode == "create":
        if idea is None and not text:
            raise UsageError("Write /idea first, or give a text: /query <what you look for>")
        project.store.set_input(INPUT_KEY, text)
    extra = project.store.get_input(INPUT_KEY) or ""
    inputs = ""
    if idea is not None:
        inputs += f"Project idea ({idea_format.FILE_NAME}):\n{read_text(idea_path(project))}\n\n"
    if extra:
        inputs += f"User request:\n{extra}\n"
    criteria = idea_format.criteria_ids(idea) if idea else []
    avoid = None
    path = queries_path(project)
    if mode == "clear":
        old = load_queries(project) or {"queries": []}
        avoid = [q["text"] for q in old["queries"]] + [q["arxiv_query"] for q in old["queries"]]

    def merge(data: dict) -> dict:
        if idea is not None:
            data = {**data, "title": idea["title"]}
        return data

    data = produce(
        ctx,
        "queries",
        mode,
        path,
        inputs,
        lambda d: queries_format.check(d, criteria, avoid),
        merge,
        instruction=text if mode == "edit" else None,
    )
    write_document(project, "queries", path, data, input_hash(project))
    lines = [f"Wrote {project.relative(path)}:"]
    lines.extend(f"  {q['id']:>3}  {q['text']}" for q in data["queries"])
    lines.append("Run one with /search Q1.")
    ctx.write("\n".join(lines))
