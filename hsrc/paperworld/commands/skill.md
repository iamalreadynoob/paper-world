# `skill.py`

The `/skill` command: make a Claude Code skill from the project files.

- The skill folder is `skills/<name>/`, with `SKILL.md` and a `references` folder.
- `SKILL.md` starts with YAML front matter: `name` and `description`.
- The `references` folder holds a copy of `IDEA.md` and `ACTIONS.md`, and one file for each source paper: its summary and the `What to take` list of its evaluation.
- The source papers have the verdict `adopt` or `maybe`. When the setting `skill.min_score` has a value, they must also have a score of that value or more. `skill.min_score` uses the value of `actionable.min_score` when it has no value.
- Each run makes the skill folder again.

## Module

**Arguments**

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `NAME_PATTERN` | re.Pattern | Pattern of a skill name: lowercase words with `-`, 64 characters or fewer | `^[a-z0-9]+(-[a-z0-9]+)*$` |
| `MAX_DESCRIPTION` | int | Largest number of characters in the description | `1024` |
| `SCHEMA` | dict | JSON schema of the model answer: `name`, `description`, `body` | - |
| `THRESHOLD_KEY` | str | Setting of the lowest score of a source paper | `"skill.min_score"` |

**Methods**

| Name | Scope | Returns | Description |
| --- | --- | --- | --- |
| `check_skill` | public | list[str] | Return the errors of skill data |
| `render_skill` | public | str | Write the text of `SKILL.md` |
| `reference_text` | public | str | Write the reference file of one source paper |
| `run` | public | None | Run the `/skill` command |

### `check_skill`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `data` | dict | Skill data | - |
| `name` | str \| None | Skill name from the user, or None | `None` |

#### Instructions

1. Get the errors from `check_schema` with `SCHEMA`. If there are errors, return them.
2. If `name` is None, add an error when the name does not match `NAME_PATTERN` or has more than 64 characters.
3. Add an error when the description has more than `MAX_DESCRIPTION` characters.
4. Add an error when the body starts with `---`.
5. Return the errors.

### `render_skill`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `data` | dict | Skill data | - |

#### Instructions

1. Return the body with the front matter `name` and `description` from `join_frontmatter`.

### `reference_text`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `summary_text` | str | Text of the `SUMMARY.md` of the paper | - |
| `evaluation` | dict | Evaluation data of the paper | - |

#### Instructions

1. Return `summary_text`, then a `## What to take` section with the `take` items of `evaluation`.

### `run`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `ctx` | Context | Command context | - |
| `args` | list[str] | Optional skill name | - |

#### Instructions

1. Get the project. @GUARD(there is one name or no name, `UsageError`).
2. If there is a name, @GUARD(the name matches `NAME_PATTERN` and has 64 characters or fewer, `UsageError`).
3. @GUARD(`IDEA.md` and `ACTIONS.md` exist, `UsageError`: run `/idea` and `/actionable` first).
4. Get the threshold from `Settings.get_score` with `THRESHOLD_KEY`. Get the source papers from `paperworld.commands.actionable.select_sources`, with the papers from `paperworld.commands.actionable.collect` and the threshold.
   1. @GUARD(there is a source paper, `UsageError` with `paperworld.commands.actionable.no_sources_message`).
5. Make the inputs: the text of `IDEA.md` and `ACTIONS.md`, the summary of each source paper, the list of reference file names, and the name when there is one.
6. Get the data from `paperworld.llm.generate` with the task `skill`, the messages of `build_messages` for `skill` and `create`, `SCHEMA` and `check_skill`.
7. If there is a name, use the name in the data.
8. Remove the old skill folder with the same name, when it exists.
9. Write `SKILL.md` with `render_skill`, `references/IDEA.md`, `references/ACTIONS.md`, and `references/<paper id>.md` with `reference_text` for each source paper.
10. Show the path of the skill folder.
11. Show the message from `paperworld.commands.actionable.below_threshold_message`, when there is one.
