"""The ``/evaluate`` command: make, edit or clear ``EVALUATION.md`` of papers.

``/evaluate <ids | all>`` evaluates the papers that have a summary and no
evaluation. The evaluation compares the summary with the criteria of
``IDEA.md``.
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
from paperworld.commands.extract import load_summary, summary_path
from paperworld.commands.idea import idea_path, load_idea
from paperworld.errors import PaperWorldError, UsageError
from paperworld.formats import evaluation as evaluation_format
from paperworld.formats import idea as idea_format

if TYPE_CHECKING:
    from paperworld.context import Context
    from paperworld.projects import Project


def evaluation_path(project: Project, paper_id: str) -> Path:
    """Return the path of the ``EVALUATION.md`` of a paper.

    Args:
        project: Open project.
        paper_id: Id of the paper.
    """
    return project.paper_dir(paper_id) / evaluation_format.FILE_NAME


def load_evaluation(project: Project, paper_id: str) -> dict | None:
    """Read the ``EVALUATION.md`` of a paper, or return None.

    Args:
        project: Open project.
        paper_id: Id of the paper.
    """
    return read_document(evaluation_path(project, paper_id), "evaluation")


def input_hash(project: Project, paper_id: str) -> str | None:
    """Return the hash of ``IDEA.md`` and the summary of a paper, or None.

    Args:
        project: Open project.
        paper_id: Id of the paper.
    """
    idea_text = read_text(idea_path(project))
    summary_text = read_text(summary_path(project, paper_id))
    if not idea_text or not summary_text:
        return None
    return hash_text(idea_text, summary_text)


def evaluate_one(ctx: Context, paper: dict, idea: dict, mode: str, instruction: str | None) -> None:
    """Make, edit or clear the evaluation of one paper.

    Args:
        ctx: Command context.
        paper: Paper from the store.
        idea: Idea data.
        mode: ``create``, ``edit`` or ``clear``.
        instruction: Change request, for ``edit``.
    """
    project = ctx.require_project()
    pid = paper["id"]
    summary = load_summary(project, pid)
    if summary is None:
        raise UsageError(f"{pid} has no summary. Run /extract {pid} first.")
    inputs = (
        f"Project idea ({idea_format.FILE_NAME}):\n{read_text(idea_path(project))}\n\n"
        f"Paper summary ({pid}):\n{read_text(summary_path(project, pid))}"
    )
    criteria = idea_format.criteria_ids(idea)
    path = evaluation_path(project, pid)
    data = produce(
        ctx,
        "evaluation",
        mode,
        path,
        inputs,
        lambda d: evaluation_format.check(d, criteria),
        lambda answer: evaluation_format.merge(answer, pid, summary["title"]),
        instruction=instruction,
    )
    write_document(project, "evaluation", path, data, input_hash(project, pid) or "")
    ctx.write(f"{pid}: {data['verdict']} ({data['score']}/10), wrote {project.relative(path)}")


def run(ctx: Context, args: list[str]) -> None:
    """Run the ``/evaluate`` command.

    Args:
        ctx: Command context.
        args: Paper selection, then the mode words.
    """
    from paperworld.commands.library import select_papers

    project = ctx.require_project()
    if not args:
        raise UsageError("Give the papers: /evaluate all, /evaluate 1,2, /evaluate <id> clear")
    idea = load_idea(project)
    if idea is None:
        raise UsageError("No IDEA.md yet. Run /idea first.")
    selected = select_papers(project, args[0])
    mode, instruction = parse_mode(args[1:])
    if mode == "create" and instruction:
        raise UsageError("Unknown words after the papers. Use 'edit <request>' or 'clear'.")
    if mode != "create" and len(selected) != 1:
        raise UsageError(f"'{mode}' works on one paper at a time.")
    for paper in selected:
        if mode == "create" and evaluation_path(project, paper["id"]).exists():
            ctx.write(f"{paper['id']}: has an evaluation, skipped. Use edit or clear to change it.")
            continue
        try:
            evaluate_one(ctx, paper, idea, mode, instruction or None)
        except PaperWorldError as error:
            if len(selected) == 1:
                raise
            ctx.write(f"{paper['id']}: Error: {error}")
