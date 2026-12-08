"""The ``/actionable`` command: make, edit, clear and show ``ACTIONS.md``.

The papers with the verdict ``adopt`` or ``maybe`` are the sources. The other
evaluated papers go to ``Not used``. ``/actionable show`` shows the actions
as a card. Each write updates the metadata of ``ACTIONS.md``; ``/actionable
clear`` keeps the time of creation and adds to the tokens.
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
