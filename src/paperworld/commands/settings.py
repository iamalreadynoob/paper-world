"""The ``/set``, ``/unset`` and ``/config`` commands.

At the selection level, ``/set`` and ``/unset`` change the global store. At
the project level, they change the project store; with ``--global``, they
change the global store.
"""

from __future__ import annotations

import os
from typing import TYPE_CHECKING

from paperworld.errors import UsageError
from paperworld.textui import format_table

if TYPE_CHECKING:
    from paperworld.context import Context


def split_scope(ctx: Context, args: list[str]) -> tuple[str, list[str]]:
    """Find the store to change and remove ``--global`` from the arguments.

    Args:
        ctx: Command context.
        args: Command arguments.

    Returns:
        ``global`` or ``project``, and the other arguments.
    """
    rest = [arg for arg in args if arg != "--global"]
    if len(rest) != len(args) or ctx.project is None:
        return "global", rest
    return "project", rest


def set_command(ctx: Context, args: list[str]) -> None:
    """Run the ``/set`` command.

    Args:
        ctx: Command context.
        args: Key, value and the optional ``--global``.
    """
    scope, rest = split_scope(ctx, args)
    if len(rest) < 2:
        raise UsageError("Give a key and a value: /set <key> <value> [--global]")
    key, value = rest[0], " ".join(rest[1:])
    ctx.settings.set(key, value, scope)
    ctx.write(f"{key} = {value} ({scope})")


def unset_command(ctx: Context, args: list[str]) -> None:
    """Run the ``/unset`` command.

    Args:
        ctx: Command context.
        args: Key and the optional ``--global``.
    """
    scope, rest = split_scope(ctx, args)
    if len(rest) != 1:
        raise UsageError("Give one key: /unset <key> [--global]")
    ctx.settings.unset(rest[0], scope)
    ctx.write(f"{rest[0]} removed ({scope})")


def config_command(ctx: Context, args: list[str]) -> None:
    """Run the ``/config`` command.

    Args:
        ctx: Command context.
        args: Not used.
    """
    rows = [list(row) for row in ctx.settings.rows()]
    ctx.write(format_table(["Key", "Value", "Source"], rows))
    name = ctx.settings.get("api_key_env") or ""
    state = "set" if os.environ.get(name) else "NOT set"
    ctx.write(f"API key: environment variable {name} is {state}.")
