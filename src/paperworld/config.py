"""Find the value of each setting, and the source of the value.

The order is: project store, global store, environment variable, default.
The API key is never in a store: the setting ``api_key_env`` gives the name
of the environment variable that holds the key. ``model.<task>`` settings use
the value of ``model.default`` when they have no value.
``actionable.min_score`` and ``skill.min_score`` are score thresholds from 0
to 10. They have no default. ``skill.min_score`` uses the value of
``actionable.min_score`` when it has no value.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import TYPE_CHECKING

from paperworld.errors import PaperWorldError, UsageError

if TYPE_CHECKING:
    from paperworld.store import Store

TASKS: tuple[str, ...] = ("idea", "query", "extract", "evaluate", "actionable", "skill")

DEFAULTS: dict[str, str | None] = {
    "base_url": "https://api.openai.com/v1",
    "api_key_env": "PAPERWORLD_API_KEY",
    "model.default": None,
    "projects_dir": "~/paperworld/projects",
    "search.max_results": "20",
    "search.category": "",
    "extract.max_chars": "120000",
    "actionable.min_score": None,
    "skill.min_score": None,
}

ENV_VARS: dict[str, str] = {
    "base_url": "PAPERWORLD_BASE_URL",
    "model.default": "PAPERWORLD_MODEL",
    "projects_dir": "PAPERWORLD_PROJECTS_DIR",
}

INT_KEYS: frozenset[str] = frozenset({"search.max_results", "extract.max_chars"})

SCORE_KEYS: frozenset[str] = frozenset({"actionable.min_score", "skill.min_score"})

FALLBACKS: dict[str, str] = {"skill.min_score": "actionable.min_score"}

SCOPES: tuple[str, ...] = ("project", "global")


def config_dir() -> Path:
    """Return the folder of the global settings store.

    Returns:
        ``PAPERWORLD_CONFIG_DIR`` when it is set, else ``~/.config/paperworld``.
    """
    value = os.environ.get("PAPERWORLD_CONFIG_DIR")
    if value:
        return Path(value).expanduser()
    return Path("~/.config/paperworld").expanduser()


def is_known_key(key: str) -> bool:
    """Tell if a key is a known setting.

    Args:
        key: Setting key.

    Returns:
        True for the keys in ``DEFAULTS`` and for ``model.<task>``.

    >>> is_known_key("model.extract"), is_known_key("colour")
    (True, False)
    """
    if key in DEFAULTS:
        return True
    return key.startswith("model.") and key[len("model.") :] in TASKS


class Settings:
    """Give the value of each setting from the project store, the global store,
    the environment or the defaults.

    Args:
        global_store: Store of the global settings.
        project_store: Store of the open project, or None at the selection level.
    """

    def __init__(self, global_store: Store, project_store: Store | None = None) -> None:
        self.global_store = global_store
        self.project_store = project_store

    def resolve(self, key: str) -> tuple[str | None, str]:
        """Return the value of a setting and the name of its source.

        Args:
            key: Setting key.

        Returns:
            The value (None when there is none) and the source: ``project``,
            ``global``, ``env``, ``model.default``, the key in ``FALLBACKS``
            or ``default``.

        Raises:
            UsageError: The key is not a known setting.
        """
        if not is_known_key(key):
            raise UsageError(f"Unknown setting {key!r}. Type /config to see the settings.")
        if self.project_store is not None:
            value = self.project_store.get_setting(key)
            if value is not None:
                return value, "project"
        value = self.global_store.get_setting(key)
        if value is not None:
            return value, "global"
        env_name = ENV_VARS.get(key)
        if env_name and os.environ.get(env_name):
            return os.environ[env_name], "env"
        if key.startswith("model.") and key != "model.default":
            value, _ = self.resolve("model.default")
            return value, "model.default"
        if key in FALLBACKS:
            value, _ = self.resolve(FALLBACKS[key])
            return value, FALLBACKS[key]
        return DEFAULTS[key], "default"

    def get(self, key: str) -> str | None:
        """Return the value of a setting.

        Args:
            key: Setting key.

        Returns:
            The value, or None when the setting has no value.
        """
        return self.resolve(key)[0]

    def get_int(self, key: str) -> int:
        """Return the value of a whole-number setting.

        Args:
            key: Setting key in ``INT_KEYS``.

        Returns:
            The value as an integer.
        """
        return int(self.get(key) or 0)

    def get_score(self, key: str) -> int | None:
        """Return the value of a score setting, or None.

        Args:
            key: Setting key in ``SCORE_KEYS``.

        Returns:
            The value as an integer, or None when the setting has no value.
        """
        value = self.get(key)
        if not value:
            return None
        return int(value)

    def set(self, key: str, value: str, scope: str) -> None:
        """Write a setting to the project store or to the global store.

        Args:
            key: Setting key.
            value: New value.
            scope: ``project`` or ``global``.

        Raises:
            UsageError: The key, the value or the scope is not correct.
        """
        if key == "api_key":
            raise UsageError(
                "paperworld does not store API keys. Keep the key in an environment "
                "variable and set api_key_env to its name."
            )
        errors = []
        if not is_known_key(key):
            errors.append(f"unknown setting {key!r}")
        if key in INT_KEYS and not (value.isdigit() and int(value) > 0):
            errors.append(f"{key} must be a whole number more than 0")
        if key in SCORE_KEYS and not (value.isascii() and value.isdigit() and int(value) <= 10):
            errors.append(f"{key} must be a whole number from 0 to 10")
        if scope not in SCOPES:
            errors.append(f"unknown scope {scope!r}")
        if scope == "project" and self.project_store is None:
            errors.append("no project is open")
        if errors:
            raise UsageError("; ".join(errors))
        store = self.project_store if scope == "project" else self.global_store
        assert store is not None
        store.set_setting(key, value)

    def unset(self, key: str, scope: str) -> None:
        """Remove a setting from the project store or from the global store.

        Args:
            key: Setting key.
            scope: ``project`` or ``global``.

        Raises:
            UsageError: The key is not known, or no project is open for ``project``.
        """
        if not is_known_key(key):
            raise UsageError(f"Unknown setting {key!r}.")
        if scope == "project" and self.project_store is None:
            raise UsageError("No project is open.")
        store = self.project_store if scope == "project" else self.global_store
        assert store is not None
        store.delete_setting(key)

    def rows(self) -> list[tuple[str, str, str]]:
        """Return all settings with their values and sources.

        Returns:
            One tuple of key, value and source for each setting.
        """
        keys = list(DEFAULTS) + [f"model.{task}" for task in TASKS]
        rows = []
        for key in keys:
            value, source = self.resolve(key)
            rows.append((key, value if value else "(not set)", source))
        return rows

    def api_key(self) -> str:
        """Return the API key from the environment.

        Returns:
            The value of the environment variable named by ``api_key_env``.

        Raises:
            PaperWorldError: The environment variable has no value.
        """
        name = self.get("api_key_env") or "PAPERWORLD_API_KEY"
        value = os.environ.get(name)
        if not value:
            raise PaperWorldError(
                f"No API key: set the environment variable {name}, "
                "or point api_key_env to another variable."
            )
        return value

    def model_for(self, task: str) -> str:
        """Return the model for a task.

        Args:
            task: Task name from ``TASKS``.

        Returns:
            The value of ``model.<task>``, or of ``model.default``.

        Raises:
            PaperWorldError: No model is set.
        """
        value = self.get(f"model.{task}")
        if not value:
            raise PaperWorldError(
                "No model is set. Use /set model.default <model> or set PAPERWORLD_MODEL."
            )
        return value

    def projects_dir(self) -> Path:
        """Return the folder of the projects.

        Returns:
            The setting ``projects_dir`` with the home folder expanded.
        """
        return Path(self.get("projects_dir") or DEFAULTS["projects_dir"] or ".").expanduser()
