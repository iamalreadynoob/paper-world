"""The ``/idea`` command: make, edit, clear and show ``IDEA.md``, and answer its open questions.

``/idea show`` shows the idea as a card. The card does not list the open
questions: it tells their number, and the command that lists them.
``/idea questions`` lists the open questions with their numbers.
``/idea answer <n> <answer>`` sends the answer of open question ``n`` to the
model. The model removes the question, and changes the other parts of the
idea to agree with the answer. Each write updates the metadata of
``IDEA.md``: the models, the total tokens and the update time. ``/idea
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
from paperworld.errors import UsageError
from paperworld.formats import idea as idea_format

if TYPE_CHECKING:
    from paperworld.context import Context
    from paperworld.projects import Project

INPUT_KEY: str = "idea.text"
TASK: str = "idea"
ANSWER_REQUEST: str = (
    'The user answers the open question "{question}" with: {answer}\n'
    "Remove this question from open_questions. Update the other parts of the document "
    "so that they agree with the answer."
)


def idea_path(project: Project) -> Path:
    """Return the path of ``IDEA.md``.

    Args:
        project: Open project.
    """
    return project.path(idea_format.FILE_NAME)


def load_idea(project: Project) -> dict | None:
    """Read ``IDEA.md``, or return None.

    Args:
        project: Open project.

    Raises:
        FormatError: ``IDEA.md`` does not obey its format.
    """
    return read_document(idea_path(project), "idea")


def require_idea(project: Project) -> dict:
    """Read ``IDEA.md``, which must exist.

    Args:
        project: Open project.

    Raises:
        UsageError: ``IDEA.md`` does not exist.
        FormatError: ``IDEA.md`` does not obey its format.
    """
    data = load_idea(project)
    if data is None:
        raise UsageError(f"{idea_format.FILE_NAME} does not exist yet. Make it with /idea <text>.")
    return data


def description(project: Project) -> str:
    """Return the project description for the model.

    Args:
        project: Open project.

    Returns:
        The saved description, or the text of ``IDEA.md`` when there is none.
    """
    return project.store.get_input(INPUT_KEY) or read_text(idea_path(project))


def save_idea(ctx: Context, data: dict, previous: dict | None, first_call: int) -> None:
    """Add the metadata to idea data, and write ``IDEA.md``.

    Args:
        ctx: Command context.
        data: Idea data from the model.
        previous: Data of the old ``IDEA.md``, or None for a new file.
        first_call: Id from ``Store.last_llm_call`` before the model requests.
    """
    project = ctx.require_project()
    old = previous["metadata"] if previous else None
    data["metadata"] = make_metadata(ctx, TASK, old, first_call, idea_format.FORMAT_VERSION)
    write_document(project, "idea", idea_path(project), data, hash_text(description(project)))


def idea_card(data: dict, width: int, color: bool) -> str:
    """Write idea data as a card for the terminal.

    Args:
        data: Idea data, with ``metadata``.
        width: Width of the card, in characters.
        color: True to add terminal colors.
    """
    meta = data["metadata"]
    header = [
        data["title"],
        f"Format v{meta['format_version']} · {', '.join(meta['models'])} · "
        f"{meta['tokens']:,} tokens",
        f"Created {meta['created']} · Updated {meta['updated']}",
    ]

    def bullets(items: list[str]) -> list[tuple[str, str]]:
        return [("• ", item) for item in items] or [("", "None.")]

    sections = [
        ("Problem", [("", data["problem"])]),
        ("Goal", [("", data["goal"])]),
        ("In scope", bullets(data["in_scope"])),
        ("Out of scope", bullets(data["out_of_scope"])),
        ("Constraints", bullets(data["constraints"])),
        (
            "Key concepts",
            bullets([f"{c['term']}: {c['definition']}" for c in data["key_concepts"]]),
        ),
        (
            "Evaluation criteria",
            [(f"{c['id']}  ", f"{c['name']}: {c['description']}") for c in data["criteria"]],
        ),
    ]
    count = len(data["open_questions"])
    if count == 0:
        footer = "No open questions."
    elif count == 1:
        footer = "You have 1 open question. View it with /idea questions."
    else:
        footer = f"You have {count} open questions. View them with /idea questions."
    return textui.format_card(header, sections, footer, width, color)


def run(ctx: Context, args: list[str]) -> None:
    """Run the ``/idea`` command.

    ``/idea <text>`` makes ``IDEA.md`` from the project description.
    ``/idea edit <request>`` and ``/idea clear`` change it. ``/idea show``,
    ``/idea questions`` and ``/idea answer`` show it and answer its open
    questions.

    Args:
        ctx: Command context.
        args: Command arguments.
    """
    project = ctx.require_project()
    subcommands = {"show": show_idea, "questions": list_questions, "answer": answer_question}
    if args and args[0] in subcommands:
        subcommands[args[0]](ctx, args[1:])
        return
    mode, text = parse_mode(args)
    if mode == "create":
        if not text:
            raise UsageError("Describe the project idea: /idea <text>")
        project.store.set_input(INPUT_KEY, text)
    previous = load_idea(project)
    first_call = project.store.last_llm_call()
    inputs = f"Project description from the user:\n{description(project)}"
    path = idea_path(project)
    data = produce(
        ctx,
        "idea",
        mode,
        path,
        inputs,
        idea_format.check,
        instruction=text if mode == "edit" else None,
    )
    save_idea(ctx, data, previous, first_call)
    ctx.write(f"Wrote {project.relative(path)} with {len(data['criteria'])} evaluation criteria.")


def show_idea(ctx: Context, args: list[str]) -> None:
    """Show ``IDEA.md`` as a card.

    Args:
        ctx: Command context.
        args: Other arguments of ``/idea show``.

    Raises:
        UsageError: There are other words, or ``IDEA.md`` does not exist.
    """
    if args:
        raise UsageError("'show' takes no other words.")
    data = require_idea(ctx.require_project())
    ctx.write(idea_card(data, textui.card_width(), banner.use_color()))


def list_questions(ctx: Context, args: list[str]) -> None:
    """Show the open questions of ``IDEA.md`` with their numbers.

    Args:
        ctx: Command context.
        args: Other arguments of ``/idea questions``.

    Raises:
        UsageError: There are other words, or ``IDEA.md`` does not exist.
    """
    if args:
        raise UsageError("'questions' takes no other words.")
    questions = require_idea(ctx.require_project())["open_questions"]
    if not questions:
        ctx.write(f"{idea_format.FILE_NAME} has no open questions.")
        return
    lines = ["Open questions:"]
    lines.extend(f"{number}. {question}" for number, question in enumerate(questions, start=1))
    lines.append("")
    lines.append("Answer one with /idea answer <n> <answer>.")
    ctx.write("\n".join(lines))


def answer_question(ctx: Context, args: list[str]) -> None:
    """Answer one open question, and update ``IDEA.md`` with the answer.

    Args:
        ctx: Command context.
        args: Other arguments of ``/idea answer``: the number, then the answer.

    Raises:
        UsageError: The number or the answer is missing, or there is no open
            question with the number.
    """
    answer = " ".join(args[1:]).strip()
    if not args or not args[0].isdigit() or not answer:
        raise UsageError("Use /idea answer <n> <answer>.")
    project = ctx.require_project()
    previous = require_idea(project)
    questions = previous["open_questions"]
    number = int(args[0])
    if not 1 <= number <= len(questions):
        raise UsageError(f"There is no open question {number}. See /idea questions.")
    question = questions[number - 1]
    first_call = project.store.last_llm_call()
    request = ANSWER_REQUEST.format(question=question, answer=answer)

    def check(data: dict) -> list[str]:
        errors = idea_format.check(data)
        if not errors and question in data["open_questions"]:
            errors.append(f"open_questions still has the answered question: {question}")
        return errors

    inputs = f"Project description from the user:\n{description(project)}"
    data = produce(ctx, "idea", "edit", idea_path(project), inputs, check, instruction=request)
    save_idea(ctx, data, previous, first_call)
    left = len(data["open_questions"])
    ctx.write(f"Answered question {number}. Open questions left: {left}.")
