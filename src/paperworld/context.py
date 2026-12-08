"""Give the commands the settings, the open project, the model client and the output."""

from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING, Any

from paperworld.errors import UsageError

if TYPE_CHECKING:
    from paperworld.config import Settings
    from paperworld.projects import Project


class Context:
    """Hold all that a command needs.

    Args:
        settings: Settings for the current level.
        project: Open project, or None at the selection level.
        llm: Model client with a ``complete_json`` method.
        write: Function that shows a text to the user.
    """

    def __init__(
        self,
        settings: Settings,
        project: Project | None,
        llm: Any,
        write: Callable[[str], None],
    ) -> None:
        self.settings = settings
        self.project = project
        self.llm = llm
        self.write = write

    def require_project(self) -> Project:
        """Return the open project.

        Raises:
            UsageError: No project is open.
        """
        if self.project is None:
            raise UsageError("Open a project first.")
        return self.project
