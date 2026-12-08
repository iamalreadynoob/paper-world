# `context.py`

Give the commands the settings, the open project, the model client and the output.

## class `Context`

Hold all that a command needs.

**Arguments**

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `settings` | Settings | Settings for the current level | - |
| `project` | Project \| None | Open project, or None at the selection level | - |
| `llm` | Any | Model client with a `complete_json` method | - |
| `write` | Callable[[str], None] | Function that shows a text to the user | - |

**Methods**

| Name | Scope | Returns | Description |
| --- | --- | --- | --- |
| `__init__` | public | None | Keep the parts |
| `require_project` | public | Project | Return the open project |

### `__init__`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `settings` | Settings | Settings for the current level | - |
| `project` | Project \| None | Open project | - |
| `llm` | Any | Model client | - |
| `write` | Callable[[str], None] | Output function | - |

#### Instructions

1. Set `self.settings`, `self.project`, `self.llm` and `self.write`.

### `require_project`

#### Arguments

None.

#### Instructions

1. @GUARD(`self.project` is not None, `UsageError`: open a project first).
2. Return `self.project`.
