"""The slash commands of the shell.

A command function gets a ``Context`` and the list of command arguments. The
shell itself runs ``/list``, ``/exit``, ``/clear`` and ``/help``.
"""

from __future__ import annotations

from collections.abc import Callable

from paperworld.commands import (
    actionable,
    evaluate,
    extract,
    folder,
    idea,
    library,
    query,
    settings,
    skill,
)

SELECTION_COMMANDS: dict[str, Callable] = {
    "set": settings.set_command,
    "unset": settings.unset_command,
    "config": settings.config_command,
}

PROJECT_COMMANDS: dict[str, Callable] = {
    **SELECTION_COMMANDS,
    "idea": idea.run,
    "query": query.run,
    "search": library.search,
    "download": library.download,
    "add": library.add,
    "papers": library.papers,
    "extract": extract.run,
    "evaluate": evaluate.run,
    "actionable": actionable.run,
    "skill": skill.run,
    "open": folder.open_command,
}

USAGE: dict[str, str] = {
    "set": "/set <key> <value>    change a setting (--global at project level)",
    "unset": "/unset <key>          remove a setting (--global at project level)",
    "config": "/config               show all settings and their sources",
    "idea": "/idea <text> | edit <request> | clear | show | questions | answer <n> <answer>",
    "query": "/query create [<text>] | show | edit <request> | clear   QUERIES.md",
    "search": "/search <Qn | text> [--max N] [--category C] [--since YEAR]",
    "download": "/download <n,n,...> | all   download search candidates",
    "add": "/add <ref> [--kind pdf|arxiv|doi|url] | /add <pdf> --to <id>",
    "papers": "/papers               list papers and their documents",
    "extract": "/extract <ids|all> [show] | <id> edit <request> | <id> clear   SUMMARY.md",
    "evaluate": "/evaluate <ids|all> [show] | <id> edit <request> | <id> clear  EVALUATION.md",
    "actionable": "/actionable | edit <request> | clear | show   ACTIONS.md",
    "skill": "/skill [<name>]        Claude Code skill in skills/<name>/",
    "open": "/open                 open the project folder in the file manager",
}
