"""The ``/idea`` command: make, edit or clear ``IDEA.md``."""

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
from paperworld.errors import UsageError
from paperworld.formats import idea as idea_format

if TYPE_CHECKING:
    from paperworld.context import Context
    from paperworld.projects import Project

INPUT_KEY: str = "idea.text"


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


def run(ctx: Context, args: list[str]) -> None:
    """Run the ``/idea`` command.

    ``/idea <text>`` makes ``IDEA.md`` from the project description.
    ``/idea edit <request>`` and ``/idea clear`` change it.

    Args:
        ctx: Command context.
        args: Command arguments.
    """
    project = ctx.require_project()
    mode, text = parse_mode(args)
    if mode == "create":
        if not text:
            raise UsageError("Describe the project idea: /idea <text>")
        project.store.set_input(INPUT_KEY, text)
    description = project.store.get_input(INPUT_KEY) or read_text(idea_path(project))
    inputs = f"Project description from the user:\n{description}"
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
    write_document(project, "idea", path, data, hash_text(description))
    ctx.write(f"Wrote {project.relative(path)} with {len(data['criteria'])} evaluation criteria.")
