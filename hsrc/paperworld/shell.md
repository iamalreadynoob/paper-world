# `shell.py`

Read the user commands and run them, at the selection level or at the project level.

- At the selection level, a text that is not a command opens the project with that name or number.
- At the project level, `/exit` goes back to the selection level. At the selection level, `/exit` stops the shell.
- An empty line separates the output from the prompt lines, so each command and its output are easy to read.

## Module

**Arguments**

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `SELECTION_PROMPT` | str | Prompt at the selection level | `"paperworld> "` |
| `PROJECT_PROMPT` | str | Prompt at the project level, with the project name | `"paperworld:{name}> "` |
| `CLEAR_SCREEN` | str | Terminal control text that clears the visible screen and moves the cursor to the top left | `"\x1b[H\x1b[2J"` |

**Methods**

| Name | Scope | Returns | Description |
| --- | --- | --- | --- |
| `default_reader` | public | Callable[[str], str] | Return the function that reads one line from the user |
| `clear_terminal` | public | None | Clear the visible screen of the terminal |

### `default_reader`

#### Arguments

None.

#### Instructions

1. If the input is a terminal, return the `prompt` method of a `prompt_toolkit.PromptSession` with a history in memory.
2. Otherwise return `input`.

### `clear_terminal`

#### Arguments

None.

#### Instructions

1. If the standard output is not a terminal, stop.
2. Write `CLEAR_SCREEN` to the standard output, and flush the standard output.

## class `Shell`

Run the command loop at two levels.

**Arguments**

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `global_store` | Store | Store of the global settings | - |
| `read_line` | Callable[[str], str] | Function that reads one line, with a prompt | - |
| `write` | Callable[[str], None] | Function that shows a text | - |
| `llm_factory` | Callable[[Settings, Store \| None], Any] | Function that makes the model client | - |
| `clear_screen` | Callable[[], None] | Function that clears the screen | - |
| `banner` | str | Header that the shell shows when it starts | - |
| `project` | Project \| None | Open project, or None at the selection level | - |
| `running` | bool | False when the shell must stop | - |
| `last` | str | Kind of the last line on the screen: `"output"`, `"prompt"`, or `""` before the first line | - |

**Methods**

| Name | Scope | Returns | Description |
| --- | --- | --- | --- |
| `__init__` | public | None | Keep the parts and start at the selection level |
| `run` | public | None | Read and run commands until the shell stops |
| `show` | public | None | Show a text, with an empty line after a prompt line |
| `read` | public | str | Read one line with a prompt, with an empty line after an output |
| `prompt` | public | str | Return the prompt of the current level |
| `settings` | public | Settings | Return the settings of the current level |
| `handle` | public | None | Run one line of user input |
| `select_project` | public | None | Open a project by name or number, or make a new project |
| `exit_level` | public | None | Go back one level, or stop the shell |
| `show_projects` | public | None | Show the numbered list of projects |
| `show_help` | public | None | Show the commands of the current level |

### `__init__`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `global_store` | Store | Store of the global settings | - |
| `read_line` | Callable[[str], str] \| None | Line reader; None uses `default_reader` | `None` |
| `write` | Callable[[str], None] | Output function | `print` |
| `llm_factory` | Callable[[Settings, Store \| None], Any] \| None | Model client factory; None uses `paperworld.llm.LLMClient` | `None` |
| `clear_screen` | Callable[[], None] | Function that clears the screen | `clear_terminal` |
| `banner` | str \| None | Header that the shell shows when it starts; None uses `paperworld.banner.render_banner` | `None` |

#### Instructions

1. Set the arguments as attributes. Use the defaults for the arguments that are None.
2. If `banner` is None, set `self.banner` from `paperworld.banner.render_banner`. Use colors when `paperworld.banner.use_color` is true.
3. Set `self.project` to None, `self.running` to true and `self.last` to `""`.

### `run`

#### Arguments

None.

#### Instructions

1. If `self.banner` is not empty, show `self.banner` with `Shell.show`, then write an empty line with `self.write`.
2. Show a welcome line and the hint `/help` with `Shell.show`.
3. While `self.running` is true:
   1. Read one line with `Shell.read` and `Shell.prompt`.
   2. If the user pushes Ctrl-C, go to the next line.
   3. If the input ends (Ctrl-D), stop the shell.
   4. Run the line with `Shell.handle`.
4. Close the open project.

### `show`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `text` | str | Text to show | - |

#### Instructions

1. If `self.last` is `"prompt"`, write an empty line with `self.write`.
2. Write `text` with `self.write`.
3. Set `self.last` to `"output"`.

### `read`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `prompt` | str | Prompt to show before the input | - |

#### Instructions

1. If `self.last` is `"output"`, write an empty line with `self.write`.
2. Set `self.last` to `"prompt"`.
3. Return one line from `self.read_line` with `prompt`.

### `prompt`

#### Arguments

None.

#### Instructions

1. If a project is open, return `PROJECT_PROMPT` with the project name.
2. Return `SELECTION_PROMPT`.

### `settings`

#### Arguments

None.

#### Instructions

1. Return a `Settings` with the global store and the store of the open project.

### `handle`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `line` | str | One line of user input | - |

#### Instructions

1. Remove the spaces at the start and at the end of `line`. If the line is empty, stop.
2. If the line does not start with `/`:
   1. At the selection level, open the project with `Shell.select_project`.
   2. At the project level, tell the user with `Shell.show` that commands start with `/`.
   3. Stop.
3. Split the line into words with shell quote rules. The first word without `/` is the command name.
4. If the name is `exit`, `list`, `help` or `clear`, run `Shell.exit_level`, `Shell.show_projects`, `Shell.show_help` or `self.clear_screen`, and stop.
5. Select the command table of the current level from `paperworld.commands`.
6. Run the command with @DISPATCH(name, command table), with a new `Context` and the other words. The `Context` shows its output with `Shell.show`.
7. If a `PaperWorldError` occurs, show `Error:` and the message with `Shell.show`. Do not stop the shell.

### `select_project`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `text` | str | Project name, or a number from `/list` | - |

#### Instructions

1. Get the projects folder from `Settings.projects_dir`.
2. If `text` is a number, use the project name at that position of `paperworld.projects.list_projects`. If the number is not in the list, raise `UsageError`.
3. If the project exists, open the project with `paperworld.projects.open_project`.
4. Otherwise:
   1. Ask the user `Create project "<name>"? [y/N]` with `Shell.read`.
   2. If the answer is not `y` or `yes`, stop.
   3. Make and open the project with `paperworld.projects.create_project`.
5. Set `self.project` to the project, and show the name of the open project.

### `exit_level`

#### Arguments

None.

#### Instructions

1. If a project is open:
   1. Close the project and set `self.project` to None.
   2. Show that the shell is back at the project selection.
2. Otherwise, set `self.running` to false.

### `show_projects`

#### Arguments

None.

#### Instructions

1. Get the names from `paperworld.projects.list_projects` with `Settings.projects_dir`.
2. If there are no names, tell the user to type a name to make a project.
3. Otherwise, show each name with its number, from 1.

### `show_help`

#### Arguments

None.

#### Instructions

1. Show `/list`, `/exit`, `/clear` and `/help` with their use at the current level.
2. Show the usage line of each command in the command table of the current level, from `paperworld.commands.USAGE`.
