"""The ``/actionable`` command: make, edit or clear ``ACTIONS.md``.

The papers with the verdict ``adopt`` or ``maybe`` are the sources. The other
evaluated papers go to ``Not used``.
"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from paperworld.commands.documents import (
    hash_text,
    parse_mode,
    produce,
    read_text,
    write_document,
)
from paperworld.commands.evaluate import evaluation_path, load_evaluation
from paperworld.commands.extract import summary_path
from paperworld.commands.idea import idea_path, load_idea
from paperworld.errors import UsageError
from paperworld.formats import actions as actions_format
from paperworld.formats import idea as idea_format

if TYPE_CHECKING:
    from paperworld.context import Context
    from paperworld.projects import Project

SOURCE_VERDICTS: tuple[str, ...] = ("adopt", "maybe")


def actions_path(project: Project) -> Path:
    """Return the path of ``ACTIONS.md``.

    Args:
        project: Open project.
    """
    return project.path(actions_format.FILE_NAME)


def collect(project: Project) -> list[tuple[dict, dict]]:
    """Return each paper that has an evaluation, with the evaluation.

    Args:
        project: Open project.
    """
    result = []
    for paper in project.store.list_papers():
        found = load_evaluation(project, paper["id"])
        if found is not None:
            result.append((paper, found))
    return result


def input_hash(project: Project) -> str:
    """Return the hash of ``IDEA.md`` and of all summaries and evaluations of
    the evaluated papers.

    Args:
        project: Open project.
    """
    parts = [read_text(idea_path(project))]
    for paper, _ in collect(project):
        parts.append(read_text(summary_path(project, paper["id"])))
        parts.append(read_text(evaluation_path(project, paper["id"])))
    return hash_text(*parts)


def run(ctx: Context, args: list[str]) -> None:
    """Run the ``/actionable`` command.

    Args:
        ctx: Command context.
        args: Nothing, or ``edit <request>``, or ``clear``.
    """
    project = ctx.require_project()
    mode, text = parse_mode(args)
    if mode == "create" and text:
        raise UsageError("/actionable takes no text. Use 'edit <request>' or 'clear'.")
    idea = load_idea(project)
    if idea is None:
        raise UsageError("No IDEA.md yet. Run /idea first.")
    evaluated = collect(project)
    sources = [(p, e) for p, e in evaluated if e["verdict"] in SOURCE_VERDICTS]
    if not sources:
        raise UsageError("No paper has the verdict adopt or maybe. Run /evaluate first.")
    source_ids = [paper["id"] for paper, _ in sources]
    known_ids = [paper["id"] for paper, _ in evaluated]
    skipped = [paper["id"] for paper, e in evaluated if e["verdict"] not in SOURCE_VERDICTS]

    blocks = [f"Project idea ({idea_format.FILE_NAME}):\n{read_text(idea_path(project))}"]
    for paper, _ in sources:
        pid = paper["id"]
        blocks.append(
            f"=== Paper {pid} ===\n{read_text(summary_path(project, pid))}\n"
            f"{read_text(evaluation_path(project, pid))}"
        )
    blocks.append(
        "Papers with the verdict skip (list them in not_used): "
        + (", ".join(skipped) if skipped else "none")
    )
    blocks.append("Use only these paper ids as sources: " + ", ".join(source_ids))
    criteria = idea_format.criteria_ids(idea)
    path = actions_path(project)
    data = produce(
        ctx,
        "actions",
        mode,
        path,
        "\n\n".join(blocks),
        lambda d: actions_format.check(d, criteria, source_ids, known_ids),
        lambda answer: actions_format.merge(answer, idea["title"]),
        instruction=text if mode == "edit" else None,
    )
    write_document(project, "actions", path, data, input_hash(project))
    ctx.write(f"Wrote {project.relative(path)} with {len(data['actions'])} actions.")
