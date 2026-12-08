"""List, make and open the project folders.

A project is a folder in ``projects_dir`` that has a ``.paperworld`` folder.
"""

from __future__ import annotations

import re
from pathlib import Path

from paperworld.errors import UsageError
from paperworld.store import Store

NAME_PATTERN: re.Pattern[str] = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}")
STATE_DIR: str = ".paperworld"
STATE_DB: str = "state.db"


def list_projects(projects_dir: Path) -> list[str]:
    """Return the names of the projects in a folder.

    Args:
        projects_dir: Folder of the projects.

    Returns:
        The sorted project names, or an empty list when the folder does not exist.
    """
    if not projects_dir.is_dir():
        return []
    return sorted(p.name for p in projects_dir.iterdir() if (p / STATE_DIR).is_dir())


def project_exists(projects_dir: Path, name: str) -> bool:
    """Tell if a project exists.

    Args:
        projects_dir: Folder of the projects.
        name: Project name.
    """
    return (projects_dir / name / STATE_DIR).is_dir()


def create_project(projects_dir: Path, name: str) -> Project:
    """Make a project folder and open it.

    Args:
        projects_dir: Folder of the projects.
        name: Project name: letters, digits, ``.``, ``_`` and ``-``.

    Returns:
        The open project.

    Raises:
        UsageError: The name is not correct, or the project exists.
    """
    if not NAME_PATTERN.fullmatch(name):
        raise UsageError(
            f"{name!r} is not a correct project name. Use 1 to 64 letters, digits, "
            "'.', '_' or '-', and start with a letter or a digit."
        )
    if project_exists(projects_dir, name):
        raise UsageError(f"Project {name!r} exists.")
    root = projects_dir / name
    for folder in (STATE_DIR, "papers", "skills"):
        (root / folder).mkdir(parents=True, exist_ok=True)
    return open_project(projects_dir, name)


def open_project(projects_dir: Path, name: str) -> Project:
    """Open a project that exists.

    Args:
        projects_dir: Folder of the projects.
        name: Project name.

    Returns:
        The open project.

    Raises:
        UsageError: The project does not exist.
    """
    if not project_exists(projects_dir, name):
        raise UsageError(f"No project {name!r}. Type /list to see the projects.")
    return Project(name, projects_dir / name)


class Project:
    """Give the paths and the store of one open project.

    Args:
        name: Project name.
        root: Project folder.
    """

    def __init__(self, name: str, root: Path) -> None:
        self.name = name
        self.root = root
        self.store = Store(root / STATE_DIR / STATE_DB)

    def path(self, *parts: str) -> Path:
        """Return a path in the project folder.

        Args:
            *parts: Path parts.
        """
        return self.root.joinpath(*parts)

    def paper_dir(self, paper_id: str) -> Path:
        """Return the folder of one paper.

        Args:
            paper_id: Id of the paper.
        """
        return self.root / "papers" / paper_id

    def relative(self, path: Path) -> str:
        """Return a path relative to the project folder, with ``/``.

        Args:
            path: Path in the project folder.
        """
        return path.relative_to(self.root).as_posix()

    def close(self) -> None:
        """Close the store."""
        self.store.close()
