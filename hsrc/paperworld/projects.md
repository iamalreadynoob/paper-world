# `projects.py`

List, make and open the project folders.

- A project is a folder in `projects_dir` that has a `.paperworld` folder.

## Module

**Arguments**

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `NAME_PATTERN` | re.Pattern | Pattern of a correct project name: letters, digits, `.`, `_` and `-` | `[A-Za-z0-9][A-Za-z0-9._-]{0,63}` |
| `STATE_DIR` | str | Folder of the project state | `".paperworld"` |
| `STATE_DB` | str | File name of the project store | `"state.db"` |

**Methods**

| Name | Scope | Returns | Description |
| --- | --- | --- | --- |
| `list_projects` | public | list[str] | Return the names of the projects in a folder |
| `project_exists` | public | bool | Tell if a project exists |
| `create_project` | public | Project | Make a project folder and open it |
| `open_project` | public | Project | Open a project that exists |

### `list_projects`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `projects_dir` | Path | Folder of the projects | - |

#### Instructions

1. If `projects_dir` does not exist, return an empty list.
2. Return the sorted names of the subfolders that have a `STATE_DIR` folder.

### `project_exists`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `projects_dir` | Path | Folder of the projects | - |
| `name` | str | Project name | - |

#### Instructions

1. Return true when the folder `name` in `projects_dir` has a `STATE_DIR` folder.

### `create_project`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `projects_dir` | Path | Folder of the projects | - |
| `name` | str | Project name | - |

#### Instructions

1. @GUARD(`name` matches `NAME_PATTERN` fully, `UsageError` with the name rules).
2. @GUARD(the project does not exist, `UsageError`).
3. Make the folders `name/STATE_DIR`, `name/papers` and `name/skills` in `projects_dir`.
4. Return the project from `open_project`.

### `open_project`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `projects_dir` | Path | Folder of the projects | - |
| `name` | str | Project name | - |

#### Instructions

1. @GUARD(`project_exists`, `UsageError` with the name).
2. Return a `Project` with `name` and the project folder.

## class `Project`

Give the paths and the store of one open project.

**Arguments**

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `name` | str | Project name | - |
| `root` | Path | Project folder | - |
| `store` | Store | Project store in `STATE_DIR` | - |

**Methods**

| Name | Scope | Returns | Description |
| --- | --- | --- | --- |
| `__init__` | public | None | Keep the name and the folder, and open the store |
| `path` | public | Path | Return a path in the project folder |
| `paper_dir` | public | Path | Return the folder of one paper |
| `relative` | public | str | Return a path relative to the project folder, with `/` |
| `close` | public | None | Close the store |

### `__init__`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `name` | str | Project name | - |
| `root` | Path | Project folder | - |

#### Instructions

1. Set `self.name` to `name` and `self.root` to `root`.
2. Open `self.store` at `root/STATE_DIR/STATE_DB` with `paperworld.store.Store`.

### `path`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `parts` | str | Path parts, as positional arguments | - |

#### Instructions

1. Return `self.root` joined with `parts`.

### `paper_dir`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `paper_id` | str | Id of the paper | - |

#### Instructions

1. Return `self.root/papers/paper_id`.

### `relative`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `path` | Path | Path in the project folder | - |

#### Instructions

1. Return `path` relative to `self.root`, with `/` between the parts.

### `close`

#### Arguments

None.

#### Instructions

1. Close `self.store`.
