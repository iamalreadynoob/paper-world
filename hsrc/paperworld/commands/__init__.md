# `__init__.py`

Give the command tables of the selection level and of the project level.

- A command function gets a `Context` and the list of command arguments.

## Module

**Arguments**

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `SELECTION_COMMANDS` | dict[str, Callable] | Commands of the selection level: `set`, `unset`, `config` | - |
| `PROJECT_COMMANDS` | dict[str, Callable] | Commands of the project level: the selection commands, then `idea`, `query`, `search`, `download`, `add`, `papers`, `extract`, `evaluate`, `actionable`, `skill`, `open` | - |
| `USAGE` | dict[str, str] | Usage line of each command, for `/help` | - |
