"""The ``/query`` command: make, edit, clear and add to ``QUERIES.md``.

``/query [<text>]`` makes 10 queries from ``IDEA.md`` and the optional text.
When there is no ``IDEA.md``, the text is required. When ``QUERIES.md``
exists, ``/query [<text>]`` adds 10 new queries after the old queries. The
old queries stay. No new query is the same as an old query. Each query has
the date when it was added; ``/query edit`` keeps the dates of the queries.
``/query clear`` replaces all queries with 10 new queries. Each write updates
the metadata of ``QUERIES.md``; ``/query clear`` keeps the time of creation
and adds to the tokens.
"""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING

from paperworld.commands.documents import (
    hash_text,
    make_metadata,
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
TASK: str = "query"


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
    previous = load_queries(project)
    if mode == "create" and previous is not None:
        mode = "append"
    if mode == "create":
        if idea is None and not text:
            raise UsageError("Write /idea first, or give a text: /query <what you look for>")
        project.store.set_input(INPUT_KEY, text)
    if mode == "append" and text:
        project.store.set_input(INPUT_KEY, text)
    extra = project.store.get_input(INPUT_KEY) or ""
    inputs = ""
    if idea is not None:
        inputs += f"Project idea ({idea_format.FILE_NAME}):\n{read_text(idea_path(project))}\n\n"
    if extra:
        inputs += f"User request:\n{extra}\n"
    criteria = idea_format.criteria_ids(idea) if idea else []
    old = previous or {"queries": [], "dates": {}, "metadata": None}
    count = len(old["queries"]) + queries_format.COUNT if mode == "append" else queries_format.COUNT
    avoid = None
    if mode == "clear":
        avoid = [q["text"] for q in old["queries"]] + [q["arxiv_query"] for q in old["queries"]]
    request = text if mode == "edit" else None
    if mode == "append":
        first_id = len(old["queries"]) + 1
        request = f"Write {queries_format.COUNT} new queries, with the ids Q{first_id} to Q{count}."
    kept_rows = old["queries"] if mode == "append" else []
    kept_dates = old["dates"] if mode in ("edit", "append") else {}
    today = datetime.now(UTC).strftime(queries_format.DATE_FORMAT)

    def merge(data: dict) -> dict:
        queries = kept_rows + data["queries"]
        dates = {q["id"]: kept_dates.get(q["id"], today) for q in queries}
        return {"queries": queries, "dates": dates}

    first_call = project.store.last_llm_call()
    path = queries_path(project)
    data = produce(
        ctx,
        "queries",
        mode,
        path,
        inputs,
        lambda d: queries_format.check(d, criteria, avoid, None if mode == "edit" else count),
        merge,
        instruction=request,
    )
    data["metadata"] = make_metadata(
        ctx, TASK, old["metadata"], first_call, queries_format.FORMAT_VERSION
    )
    write_document(project, "queries", path, data, input_hash(project))
    shown = data["queries"][len(kept_rows) :]
    if mode == "append":
        lines = [f"Added {shown[0]['id']} to {shown[-1]['id']} to {project.relative(path)}:"]
    else:
        lines = [f"Wrote {project.relative(path)}:"]
    lines.extend(f"  {q['id']:>3}  {q['text']}" for q in shown)
    lines.append(f"Run one with /search {shown[0]['id']}.")
    ctx.write("\n".join(lines))
