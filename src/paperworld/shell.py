"""Read the user commands and run them, at the selection level or at the project level.

At the selection level, a text that is not a command opens the project with
that name or number. At the project level, ``/exit`` goes back to the
selection level. At the selection level, ``/exit`` stops the shell. An empty
line separates the output from the prompt lines, so each command and its
output are easy to read.
"""

from __future__ import annotations

import shlex
import sys
from collections.abc import Callable
from typing import Any

from paperworld import banner as header
from paperworld import commands, projects
from paperworld.config import Settings
from paperworld.context import Context
from paperworld.errors import PaperWorldError, UsageError
from paperworld.llm import LLMClient
from paperworld.store import Store

SELECTION_PROMPT: str = "paperworld> "
PROJECT_PROMPT: str = "paperworld:{name}> "
CLEAR_SCREEN: str = "\x1b[H\x1b[2J"


def default_reader() -> Callable[[str], str]:
    """Return the function that reads one line from the user.

    Returns:
        The ``prompt`` method of a ``prompt_toolkit`` session on a terminal,
        else ``input``.
    """
    if sys.stdin.isatty():
        from prompt_toolkit import PromptSession

        return PromptSession().prompt
    return input


def clear_terminal() -> None:
    """Clear the visible screen of the terminal.

    Does nothing when the standard output is not a terminal.
    """
    if not sys.stdout.isatty():
        return
    sys.stdout.write(CLEAR_SCREEN)
    sys.stdout.flush()


class Shell:
    """Run the command loop at two levels.

    Args:
        global_store: Store of the global settings.
        read_line: Function that reads one line, with a prompt. None uses
            ``default_reader``.
        write: Function that shows a text.
        llm_factory: Function that makes the model client from the settings
            and the project store. None uses ``LLMClient``.
        clear_screen: Function that clears the screen.
        banner: Header that the shell shows when it starts. None uses
            ``paperworld.banner.render_banner``, with colors on a terminal.
    """

    def __init__(
        self,
        global_store: Store,
        read_line: Callable[[str], str] | None = None,
        write: Callable[[str], None] = print,
        llm_factory: Callable[[Settings, Store | None], Any] | None = None,
        clear_screen: Callable[[], None] = clear_terminal,
        banner: str | None = None,
    ) -> None:
        self.global_store = global_store
        self.read_line = read_line or default_reader()
        self.write = write
        self.llm_factory = llm_factory or LLMClient
        self.clear_screen = clear_screen
        if banner is None:
            banner = header.render_banner(color=header.use_color())
        self.banner = banner
        self.project: projects.Project | None = None
        self.running = True
        self.last = ""

    def run(self) -> None:
        """Read and run commands until the shell stops."""
        if self.banner:
            self.show(self.banner)
            self.write("")
        self.show("paperworld: type a project name to open or create it, /list, or /help.")
        try:
            while self.running:
                try:
                    line = self.read(self.prompt())
                except KeyboardInterrupt:
                    continue
                except EOFError:
                    break
                self.handle(line)
        finally:
            if self.project is not None:
                self.project.close()
                self.project = None

    def show(self, text: str) -> None:
        """Show a text, with an empty line after a prompt line.

        Args:
            text: Text to show.
        """
        if self.last == "prompt":
            self.write("")
        self.write(text)
        self.last = "output"

    def read(self, prompt: str) -> str:
        """Read one line with a prompt, with an empty line after an output.

        Args:
            prompt: Prompt to show before the input.

        Returns:
            The line that the user typed.
        """
        if self.last == "output":
            self.write("")
        self.last = "prompt"
        return self.read_line(prompt)

    def prompt(self) -> str:
        """Return the prompt of the current level."""
        if self.project is not None:
            return PROJECT_PROMPT.format(name=self.project.name)
        return SELECTION_PROMPT

    def settings(self) -> Settings:
        """Return the settings of the current level."""
        return Settings(self.global_store, self.project.store if self.project else None)

    def handle(self, line: str) -> None:
        """Run one line of user input.

        Args:
            line: One line of user input.
        """
        line = line.strip()
        if not line:
            return
        try:
            if not line.startswith("/"):
                if self.project is None:
                    self.select_project(line)
                else:
                    self.show("Commands start with '/'. Type /help to see them.")
                return
            try:
                words = shlex.split(line)
            except ValueError as error:
                raise UsageError(f"Cannot read the command: {error}") from error
            name, args = words[0][1:], words[1:]
            builtins: dict[str, Callable[[], None]] = {
                "exit": self.exit_level,
                "list": self.show_projects,
                "help": self.show_help,
                "clear": self.clear_screen,
            }
            if name in builtins:
                builtins[name]()
                return
            table = commands.PROJECT_COMMANDS if self.project else commands.SELECTION_COMMANDS
            handler = table.get(name)
            if handler is None:
                known = ", ".join(f"/{key}" for key in [*builtins, *table])
                raise UsageError(f"Unknown command /{name} here. Known commands: {known}")
            settings = self.settings()
            store = self.project.store if self.project else None
            context = Context(settings, self.project, self.llm_factory(settings, store), self.show)
            handler(context, args)
        except PaperWorldError as error:
            self.show(f"Error: {error}")

    def select_project(self, text: str) -> None:
        """Open a project by name or number, or make a new project.

        Args:
            text: Project name, or a number from ``/list``.

        Raises:
            UsageError: The number is not in the list, or the name is not correct.
        """
        projects_dir = self.settings().projects_dir()
        name = text
        if text.isdigit():
            names = projects.list_projects(projects_dir)
            index = int(text)
            if not 1 <= index <= len(names):
                raise UsageError(f"No project number {text}. Type /list to see the projects.")
            name = names[index - 1]
        if projects.project_exists(projects_dir, name):
            project = projects.open_project(projects_dir, name)
        else:
            answer = self.read(f'Create project "{name}"? [y/N] ').strip().lower()
            if answer not in ("y", "yes"):
                return
            project = projects.create_project(projects_dir, name)
        self.project = project
        self.show(f"Opened project {name}. Type /help to see the commands, /exit to go back.")

    def exit_level(self) -> None:
        """Go back one level, or stop the shell."""
        if self.project is not None:
            self.project.close()
            self.project = None
            self.show("Back at the project selection.")
        else:
            self.running = False

    def show_projects(self) -> None:
        """Show the numbered list of projects."""
        names = projects.list_projects(self.settings().projects_dir())
        if not names:
            self.show("No projects yet. Type a name to create a project.")
            return
        self.show("\n".join(f"{index}. {name}" for index, name in enumerate(names, start=1)))

    def show_help(self) -> None:
        """Show the commands of the current level."""
        lines = ["/list                 show the projects"]
        if self.project is not None:
            lines.append("/exit                 close the project, back to the selection")
            table = commands.PROJECT_COMMANDS
        else:
            lines.append("<name> | <number>     open or create a project")
            lines.append("/exit                 stop paperworld")
            table = commands.SELECTION_COMMANDS
        lines.append("/clear                clear the screen")
        lines.append("/help                 show this help")
        lines.extend(commands.USAGE[name] for name in table)
        self.show("\n".join(lines))
