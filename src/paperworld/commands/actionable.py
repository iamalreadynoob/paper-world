"""The ``/actionable`` command: make, edit, clear and show ``ACTIONS.md``.

The papers with the verdict ``adopt`` or ``maybe`` are the sources. When the
setting ``actionable.min_score`` has a value, a source paper must also have a
score of that value or more. The other evaluated papers go to ``Not used``,
with the reason. ``/actionable show`` shows the actions as a card. Each
write updates the metadata of ``ACTIONS.md``; ``/actionable clear`` keeps the
time of creation and adds to the tokens.
"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from paperworld import banner, textui
from paperworld.commands.documents import (
    hash_text,
    make_metadata,
    parse_mode,
    produce,
    read_document,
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
TASK: str = "actionable"
THRESHOLD_KEY: str = "actionable.min_score"


def actions_path(project: Project) -> Path:
    """Return the path of ``ACTIONS.md``.

    Args:
        project: Open project.
    """
    return project.path(actions_format.FILE_NAME)


def load_actions(project: Project) -> dict | None:
    """Read ``ACTIONS.md``, or return None.

    Args:
        project: Open project.

    Raises:
        FormatError: ``ACTIONS.md`` does not obey its format.
    """
    return read_document(actions_path(project), "actions")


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


def select_sources(
    evaluated: list[tuple[dict, dict]], min_score: int | None
) -> tuple[list[tuple[dict, dict]], list[tuple[str, str]]]:
    """Divide the evaluated papers into source papers and papers that are not used.

    Args:
        evaluated: Papers with their evaluations, from ``collect``.
        min_score: Lowest score of a source paper, or None for no threshold.

    Returns:
        The source papers with their evaluations, and the id and the reason of
        each paper that is not used.
    """
    sources = []
    unused = []
    for paper, evaluation in evaluated:
        if evaluation["verdict"] not in SOURCE_VERDICTS:
            unused.append((paper["id"], f"the verdict is {evaluation['verdict']}"))
        elif min_score is not None and evaluation["score"] < min_score:
            reason = f"the score {evaluation['score']} is below the threshold {min_score}"
            unused.append((paper["id"], reason))
        else:
            sources.append((paper, evaluation))
    return sources, unused


def no_sources_message(min_score: int | None, key: str) -> str:
    """Write the message for no source papers.

    Args:
        min_score: Lowest score of a source paper, or None.
        key: Setting of the threshold.
    """
    if min_score is None:
        return "No paper has the verdict adopt or maybe. Run /evaluate first."
    return (
        f"No paper with the verdict adopt or maybe has a score of {min_score} or more. "
        f"Lower {key} or remove it with /unset."
    )


def below_threshold_message(
    evaluated: list[tuple[dict, dict]], min_score: int | None
) -> str | None:
    """Write the message for the papers with a score below the threshold, or None.

    Args:
        evaluated: Papers with their evaluations, from ``collect``.
        min_score: Lowest score of a source paper, or None.

    Returns:
        The number of papers with a verdict in ``SOURCE_VERDICTS`` and a score
        below ``min_score``, in a sentence; None when there are none.
    """
    if min_score is None:
        return None
    count = sum(e["verdict"] in SOURCE_VERDICTS and e["score"] < min_score for _, e in evaluated)
    if count == 0:
        return None
    if count == 1:
        return f"1 paper with a score below {min_score} is not used."
    return f"{count} papers with a score below {min_score} are not used."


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


def actions_card(data: dict, width: int, color: bool) -> str:
    """Write action data as a card for the terminal.

    Args:
        data: Action data, with ``metadata``.
        width: Width of the card, in characters.
        color: True to add terminal colors.
    """
    meta = data["metadata"]
    header = [
        actions_format.TITLE,
        f"Format v{meta['format_version']} · {', '.join(meta['models'])} · "
        f"{meta['tokens']:,} tokens",
        f"Created {meta['created']} · Updated {meta['updated']}",
    ]

    def bullets(items: list[str]) -> list[tuple[str, str]]:
        return [("• ", item) for item in items] or [("", "None.")]

    space: list[tuple[str, str]] = []
    for action in data["actions"]:
        if space:
            space.append(("", ""))
        indent = " " * 4
        space.append((f"{action['id']:<4}", action["title"]))
        criteria = ", ".join(action["criteria"]) or "-"
        space.append(
            (
                indent,
                f"Priority {action['priority']} · Effort {action['effort']} · Criteria {criteria}",
            )
        )
        space.append((indent, f"Sources: {', '.join(action['sources'])}"))
        for label, key in (("Why", "why"), ("How", "how"), ("Comment", "comment")):
            space.append((indent, f"{label}: {action[key]}"))
    sections = [
        (
            "Synthesis",
            bullets([f"{s['text']} [{', '.join(s['sources'])}]" for s in data["synthesis"]]),
        ),
        ("Action Space", space or [("", "None.")]),
        ("Conflicts", bullets(data["conflicts"])),
        ("Not used", bullets([f"{n['paper_id']}: {n['reason']}" for n in data["not_used"]])),
    ]
    count = len(data["actions"])
    counts = ", ".join(
        f"{sum(a['priority'] == p for a in data['actions'])} {p}" for p in actions_format.PRIORITIES
    )
    noun = "action" if count == 1 else "actions"
    footer = f"{count} {noun}: {counts} priority."
    return textui.format_card(header, sections, footer, width, color)


def run(ctx: Context, args: list[str]) -> None:
    """Run the ``/actionable`` command.

    Args:
        ctx: Command context.
        args: Nothing, or ``edit <request>``, or ``clear``, or ``show``.
    """
    project = ctx.require_project()
    if args and args[0] == "show":
        show_actions(ctx, args[1:])
        return
    mode, text = parse_mode(args)
    if mode == "create" and text:
        raise UsageError("/actionable takes no text. Use 'edit <request>' or 'clear'.")
    idea = load_idea(project)
    if idea is None:
        raise UsageError("No IDEA.md yet. Run /idea first.")
    evaluated = collect(project)
    min_score = ctx.settings.get_score(THRESHOLD_KEY)
    sources, unused = select_sources(evaluated, min_score)
    if not sources:
        raise UsageError(no_sources_message(min_score, THRESHOLD_KEY))
    source_ids = [paper["id"] for paper, _ in sources]
    known_ids = [paper["id"] for paper, _ in evaluated]

    blocks = [f"Project idea ({idea_format.FILE_NAME}):\n{read_text(idea_path(project))}"]
    for paper, _ in sources:
        pid = paper["id"]
        blocks.append(
            f"=== Paper {pid} ===\n{read_text(summary_path(project, pid))}\n"
            f"{read_text(evaluation_path(project, pid))}"
        )
    blocks.append(
        "Papers that are not sources (list each in not_used with its reason):\n"
        + ("\n".join(f"- {pid}: {reason}" for pid, reason in unused) if unused else "none")
    )
    blocks.append("Use only these paper ids as sources: " + ", ".join(source_ids))
    criteria = idea_format.criteria_ids(idea)
    path = actions_path(project)
    previous = load_actions(project)
    first_call = project.store.last_llm_call()
    data = produce(
        ctx,
        "actions",
        mode,
        path,
        "\n\n".join(blocks),
        lambda d: actions_format.check(d, criteria, source_ids, known_ids),
        instruction=text if mode == "edit" else None,
    )
    old = previous["metadata"] if previous else None
    data["metadata"] = make_metadata(ctx, TASK, old, first_call, actions_format.FORMAT_VERSION)
    write_document(project, "actions", path, data, input_hash(project))
    ctx.write(f"Wrote {project.relative(path)} with {len(data['actions'])} actions.")
    message = below_threshold_message(evaluated, min_score)
    if message:
        ctx.write(message)


def show_actions(ctx: Context, args: list[str]) -> None:
    """Show ``ACTIONS.md`` as a card.

    Args:
        ctx: Command context.
        args: Other arguments of ``/actionable show``.

    Raises:
        UsageError: There are other words, or ``ACTIONS.md`` does not exist.
    """
    if args:
        raise UsageError("'show' takes no other words.")
    data = load_actions(ctx.require_project())
    if data is None:
        raise UsageError(
            f"{actions_format.FILE_NAME} does not exist yet. Make it with /actionable."
        )
    ctx.write(actions_card(data, textui.card_width(), banner.use_color()))
