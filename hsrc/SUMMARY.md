# src

## Description

Hold the Python code of Paper World, an interactive agent that changes a project idea into research knowledge that you can use.

- The user writes a project idea. The agent makes search queries, finds papers on arXiv and downloads them.
- The agent summarizes each paper, evaluates the paper against the idea, collects actions, and makes a Claude Code skill.
- Each result is a Markdown file with a strict format. The user can edit or clear each file with a command.
- The model is an OpenAI-compatible endpoint. The user sets the endpoint, the key and the models.

## Architecture

| Object | Kind | Description |
| --- | --- | --- |
| `paperworld` | folder | The paperworld package: the shell, the settings, the storage, the model client and the commands. |

### `paperworld`

The paperworld package: the shell, the settings, the storage, the model client and the commands.

- Start the shell with `python -m paperworld` or with the `paperworld` script.
