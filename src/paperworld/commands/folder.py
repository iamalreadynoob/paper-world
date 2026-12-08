"""The ``/open`` command: open the project folder in the file manager of the system.

The file manager starts as a separate process. The shell does not wait for it.
"""

from __future__ import annotations

import os
import shutil
import subprocess  # nosec B404
import sys
from pathlib import Path
from typing import TYPE_CHECKING

from paperworld.errors import PaperWorldError, UsageError

if TYPE_CHECKING:
    from paperworld.context import Context

OPENERS: dict[str, str] = {"darwin": "open"}
DEFAULT_OPENER: str = "xdg-open"


def open_folder(path: Path) -> None:
    """Open a folder in the file manager of the system.

    Args:
        path: Folder to open.

    Raises:
        PaperWorldError: The system has no program that opens a folder.
    """
    if sys.platform == "win32":
        os.startfile(path)  # type: ignore[attr-defined]  # noqa: S606
        return
    name = OPENERS.get(sys.platform, DEFAULT_OPENER)
    program = shutil.which(name)
    if program is None:
        raise PaperWorldError(f"Cannot find {name} to open the folder. The folder is {path}")
    subprocess.Popen(  # noqa: S603  # nosec B603
        [program, str(path)],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True,
    )


def open_command(ctx: Context, args: list[str]) -> None:
    """Run the ``/open`` command.

    Args:
        ctx: Command context.
        args: Command arguments. Must be empty.
    """
    project = ctx.require_project()
    if args:
        raise UsageError("/open takes no arguments.")
    open_folder(project.root)
    ctx.write(f"Opened folder {project.root}")
