# `settings.py`

The `/set`, `/unset` and `/config` commands.

- At the selection level, `/set` and `/unset` change the global store.
- At the project level, they change the project store. With `--global`, they change the global store.

## Module

**Methods**

| Name | Scope | Returns | Description |
| --- | --- | --- | --- |
| `split_scope` | public | tuple[str, list[str]] | Find the store to change and remove `--global` from the arguments |
| `set_command` | public | None | Run the `/set` command |
| `unset_command` | public | None | Run the `/unset` command |
| `config_command` | public | None | Run the `/config` command |

### `split_scope`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `ctx` | Context | Command context | - |
| `args` | list[str] | Command arguments | - |

#### Instructions

1. Remove `--global` from `args`.
2. If `--global` was in `args` or no project is open, return `global` and the other arguments.
3. Return `project` and the other arguments.

### `set_command`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `ctx` | Context | Command context | - |
| `args` | list[str] | Key, value and the optional `--global` | - |

#### Instructions

1. Get the scope and the other arguments with `split_scope`.
2. @GUARD(there is a key and a value, `UsageError`).
3. Write the key and the value, the words after the key joined with spaces, with `Settings.set`.
4. Show the key, the value and the scope.

### `unset_command`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `ctx` | Context | Command context | - |
| `args` | list[str] | Key and the optional `--global` | - |

#### Instructions

1. Get the scope and the other arguments with `split_scope`.
2. @GUARD(there is one key, `UsageError`).
3. Remove the key with `Settings.unset`, and show the key and the scope.

### `config_command`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `ctx` | Context | Command context | - |
| `args` | list[str] | Not used | - |

#### Instructions

1. Show a table of `Settings.rows` with the columns key, value and source.
2. Show the name of the API key environment variable, and if it has a value. Do not show the key.
