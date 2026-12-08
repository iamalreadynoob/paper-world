# Architecture

This page describes how the code of Paper World is organized: what each
folder of `src/` is for, and how the parts fit together.

## `src`

`src/` holds one package, `paperworld`. It is an interactive agent that turns
a project idea into research knowledge you can use: queries, papers,
summaries, evaluations, actions and a Claude Code skill.

## `paperworld`

The package runs the shell and holds the parts that every command uses.

| Module | Purpose |
| --- | --- |
| `__main__` | Starts the shell (`paperworld` or `python -m paperworld`). |
| `shell` | Reads commands at two levels: project selection and an open project. |
| `banner` | Draws the start header: a pixel art purple document with an orbital ring and the pixel art title `PAPER WORLD`, with the version, the author and the release date below them. |
| `projects` | Lists, creates and opens project folders in `projects_dir`. |
| `config` | Finds each setting in the project store, the global store, the environment or the defaults. |
| `store` | Keeps settings, papers, search candidates and file records in SQLite. |
| `context` | Hands the settings, the open project, the model client and the output to a command. |
| `llm` | Talks to an OpenAI-compatible endpoint and returns checked JSON. |
| `prompts` | Builds the model messages for each document and mode. |
| `pdftext` | Turns PDF files into text for the model. |
| `errors` | The errors the shell reports to you without stopping. |
| `textui` | Formats the text tables of the shell. |

How a document is made:

1. A command collects its inputs: your text, `IDEA.md`, a paper text, other documents.
2. `prompts` builds the messages for the mode: create, edit or clear.
3. `llm` asks the model for JSON. If the JSON breaks a format rule, the model
   gets the list of errors and tries again, up to three answers in total.
4. The format module writes the Markdown file from a fixed template, and the
   store records a hash of the inputs. A later change of an input marks the
   file as stale in `/papers`.

## `paperworld.sources`

Finds papers and gets their PDF files. `arxiv` searches the arXiv API, reads
its Atom feed and downloads PDF files, with at least 3 seconds between
requests. `resolve` detects the kind of a reference (local PDF, arXiv id,
DOI or URL) and adds the paper to the project. A paper without a PDF file gets
the status `needs-pdf` until you attach one.

## `paperworld.formats`

Defines the five strict documents: `IDEA.md`, `QUERIES.md`, `SUMMARY.md`,
`EVALUATION.md` and `ACTIONS.md`. Each module has a JSON schema for the model,
a check, a `render` function that writes Markdown, and a `parse` function that
reads it back, also after a hand edit. `schema` checks data against a small
JSON schema, and `markdown` reads and writes the shared parts: front matter,
sections, bullet lists and tables.

## `paperworld.commands`

The slash commands. `documents` is the shared engine behind create, edit and
clear for the five documents. `idea`, `query`, `extract`, `evaluate` and
`actionable` each produce one kind of document. `library` holds `/search`,
`/download`, `/add` and `/papers`. `skill` builds the Claude Code skill,
`settings` holds `/set`, `/unset` and `/config`, and `folder` holds `/open`.
