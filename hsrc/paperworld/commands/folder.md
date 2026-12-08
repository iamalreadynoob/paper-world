# `folder.py`

The `/open` command: open the project folder in the file manager of the system.

- The file manager starts as a separate process. The shell does not wait for it.

## Module

**Arguments**

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `OPENERS` | dict[str, str] | Program that opens a folder, for each value of `sys.platform` that is not Windows | `{"darwin": "open"}` |
| `DEFAULT_OPENER` | str | Program that opens a folder on all other systems | `"xdg-open"` |

**Methods**

| Name | Scope | Returns | Description |
| --- | --- | --- | --- |
| `open_folder` | public | None | Open a folder in the file manager of the system |
| `open_command` | public | None | Run the `/open` command |

### `open_folder`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `path` | Path | Folder to open | - |

#### Instructions

1. If `sys.platform` is `win32`, open `path` with `os.startfile`, and stop.
2. Get the program from `OPENERS` with `sys.platform`. If `sys.platform` is not in `OPENERS`, use `DEFAULT_OPENER`.
3. Find the full path of the program with `shutil.which`. If the program is not found, raise `PaperWorldError`. Tell the user the name of the program and the path of the folder.
4. Start the program with `path` as a separate process. Send the output and the errors of the process to the null device. Do not wait for the process.

### `open_command`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `ctx` | Context | Command context | - |
| `args` | list[str] | Command arguments | - |

#### Instructions

1. Get the open project with `Context.require_project`.
2. @GUARD(`args` is empty, `UsageError`).
3. Open the project folder with `open_folder`.
4. Show the path of the open folder.
