# `config.py`

Find the value of each setting, and the source of the value.

- The order is: project store, global store, environment variable, default.
- The API key is never in a store. The setting `api_key_env` gives the name of the environment variable with the key.
- `model.<task>` settings use the value of `model.default` when they have no value.
- `actionable.min_score` and `skill.min_score` are score thresholds from 0 to 10. They have no default. `skill.min_score` uses the value of `actionable.min_score` when it has no value.

## Module

**Arguments**

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `TASKS` | tuple[str, ...] | Tasks that can have their own model | `("idea", "query", "extract", "evaluate", "actionable", "skill")` |
| `DEFAULTS` | dict[str, str \| None] | Known setting keys and their default values | see the table in `docs/reference/configuration.md` |
| `ENV_VARS` | dict[str, str] | Environment variable for each setting that has one | `base_url`: `PAPERWORLD_BASE_URL`, `model.default`: `PAPERWORLD_MODEL`, `projects_dir`: `PAPERWORLD_PROJECTS_DIR` |
| `INT_KEYS` | frozenset[str] | Settings that must be whole numbers | `search.max_results`, `extract.max_chars` |
| `SCORE_KEYS` | frozenset[str] | Settings that must be scores: whole numbers from 0 to 10 | `actionable.min_score`, `skill.min_score` |
| `FALLBACKS` | dict[str, str] | Setting whose value a setting uses when it has no value, other than `model.default` | `skill.min_score`: `actionable.min_score` |
| `SCOPES` | tuple[str, ...] | Stores that `Settings.set` can write | `("project", "global")` |

**Methods**

| Name | Scope | Returns | Description |
| --- | --- | --- | --- |
| `config_dir` | public | Path | Return the folder of the global settings store |
| `is_known_key` | public | bool | Tell if a key is a known setting |

### `config_dir`

#### Arguments

None.

#### Instructions

1. If the environment variable `PAPERWORLD_CONFIG_DIR` has a value, return the value as a path.
2. Return `~/.config/paperworld` with the home folder expanded.

### `is_known_key`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `key` | str | Setting key | - |

#### Instructions

1. Return true when `key` is in `DEFAULTS`, or when `key` is `model.` followed by a task in `TASKS`.

## class `Settings`

Give the value of each setting from the project store, the global store, the environment or the defaults.

**Arguments**

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `global_store` | Store | Store of the global settings | - |
| `project_store` | Store \| None | Store of the open project, or None at the selection level | - |

**Methods**

| Name | Scope | Returns | Description |
| --- | --- | --- | --- |
| `__init__` | public | None | Keep the stores |
| `resolve` | public | tuple[str \| None, str] | Return the value of a setting and the name of its source |
| `get` | public | str \| None | Return the value of a setting |
| `get_int` | public | int | Return the value of a whole-number setting |
| `get_score` | public | int \| None | Return the value of a score setting, or None |
| `set` | public | None | Write a setting to the project store or to the global store |
| `unset` | public | None | Remove a setting from the project store or from the global store |
| `rows` | public | list[tuple[str, str, str]] | Return all settings with their values and sources |
| `api_key` | public | str | Return the API key from the environment |
| `model_for` | public | str | Return the model for a task |
| `projects_dir` | public | Path | Return the folder of the projects |

### `__init__`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `global_store` | Store | Store of the global settings | - |
| `project_store` | Store \| None | Store of the open project | `None` |

#### Instructions

1. Set `self.global_store` to `global_store` and `self.project_store` to `project_store`.

### `resolve`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `key` | str | Setting key | - |

#### Instructions

1. @GUARD(`is_known_key(key)`, `UsageError` with the unknown key).
2. If the project store is open and has `key`, return the value and `"project"`.
3. If the global store has `key`, return the value and `"global"`.
4. If `key` is in `ENV_VARS` and the environment variable has a value, return the value and `"env"`.
5. If `key` starts with `model.` and is not `model.default`:
   1. Return the value of `model.default` from `Settings.resolve`, and the source `"model.default"`.
6. If `key` is in `FALLBACKS`:
   1. Return the value of the fallback key from `Settings.resolve`, and the fallback key as the source.
7. Return the value in `DEFAULTS` and `"default"`.

### `get`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `key` | str | Setting key | - |

#### Instructions

1. Return the value from `Settings.resolve`.

### `get_int`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `key` | str | Setting key in `INT_KEYS` | - |

#### Instructions

1. Return the value from `Settings.get` as an integer.

### `get_score`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `key` | str | Setting key in `SCORE_KEYS` | - |

#### Instructions

1. Get the value from `Settings.get`.
2. If the value is None or empty, return None.
3. Return the value as an integer.

### `set`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `key` | str | Setting key | - |
| `value` | str | New value | - |
| `scope` | str | `project` or `global` | - |

#### Instructions

1. If `key` is `api_key`, raise `UsageError`: keep the key in an environment variable, and set `api_key_env` to its name.
2. @VALIDATE(`key`, rules):
   1. `key` is a known key from `is_known_key`.
   2. If `key` is in `INT_KEYS`, `value` is a whole number more than 0.
   3. If `key` is in `SCORE_KEYS`, `value` is a whole number from 0 to 10.
   4. `scope` is in `SCOPES`.
   5. If `scope` is `project`, a project is open.
3. Write `key` and `value` to the store of `scope`.

### `unset`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `key` | str | Setting key | - |
| `scope` | str | `project` or `global` | - |

#### Instructions

1. @GUARD(`is_known_key(key)`, `UsageError` with the unknown key).
2. If `scope` is `project` and no project is open, raise `UsageError`.
3. Remove `key` from the store of `scope`.

### `rows`

#### Arguments

None.

#### Instructions

1. For each key in `DEFAULTS`, then `model.<task>` for each task in `TASKS`:
   1. Get the value and the source from `Settings.resolve`.
   2. Write `(not set)` when the value is None or empty.
2. Return the rows of key, value and source.

### `api_key`

#### Arguments

None.

#### Instructions

1. Get the name of the environment variable from the setting `api_key_env`.
2. @GUARD(the environment variable has a value, `PaperWorldError` with the name of the variable).
3. Return the value.

### `model_for`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `task` | str | Task name from `TASKS` | - |

#### Instructions

1. Get the value of `model.<task>`.
2. @GUARD(the value is not empty, `PaperWorldError`: tell the user to set `model.default`).
3. Return the value.

### `projects_dir`

#### Arguments

None.

#### Instructions

1. Return the setting `projects_dir` as a path, with the home folder expanded.
