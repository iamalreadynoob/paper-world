# Changelog

All notable changes to this project are in this file. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project
uses [Semantic Versioning](https://semver.org/).

## Unreleased

## 1.0.0 - 2026-12-08

### Added

- Interactive shell `paperworld` with two levels: project selection (`/list`, open or create a project by name, `/exit` to quit) and an open project (`/exit` to go back).
- `/idea` writes `IDEA.md` from your project description, with evaluation criteria.
- `/query create` writes `QUERIES.md`: 10 search queries, each also in arXiv syntax. `/query` with no subcommand shows how to use it.
- `/search` searches arXiv by query id or text, with `--max`, `--category` and `--since`. `/download` saves the PDF files of the candidates you pick.
- `/add` adds a paper from a local PDF, an arXiv id or link, a DOI or a URL, with `--kind` to force the kind. `/add <pdf> --to <id>` attaches a PDF file to a paper without one.
- `/papers` lists the papers with their PDF status, summary and evaluation state, and shows stale documents.
- `/extract` writes `SUMMARY.md` for each paper, `/evaluate` writes `EVALUATION.md` against the idea, and `/actionable` writes `ACTIONS.md` from the useful papers.
- `/skill` writes a Claude Code skill with reference files from the project.
- Each of the five documents has a strict format, is checked when read back, and accepts `edit <request>` and `clear`.
- Settings with `/set`, `/unset` and `/config`, at global and project level, from environment variables, and with a model for each task. Works with any OpenAI-compatible endpoint. The API key stays in an environment variable.
- `/clear` clears the screen, at both levels of the shell.
- `/open` opens the folder of the open project in the file manager of your system.
- A start header: a pixel art purple document with an orbital ring, next to the title `PAPER WORLD` in pixel letters, with the version, the author and the release date below them. Set `NO_COLOR` to show it without colors.
- An empty line separates the header, each command and its output, so the shell is easier to read.
- `/idea show` shows `IDEA.md` as a card in the terminal. The card gives the number of open questions, not the questions.
- `/idea questions` lists the open questions of `IDEA.md`, and `/idea answer <n> <answer>` answers one. The model removes the answered question and updates the rest of the idea.
- `IDEA.md` has a `Metadata` section after the title: the format version, the models, the total tokens, and the times of creation and of the last update.
- `/query create` adds 10 new queries to an existing `QUERIES.md` and keeps the old ones. Each query has a `Date` column with the day when it was added.
- `QUERIES.md` has the title `Queries` and the same `Metadata` section as `IDEA.md`.
- `/query show` shows all queries of `QUERIES.md` as a card in the terminal.
- `/download all` downloads all candidates of the last search.
- The settings `actionable.min_score` and `skill.min_score` set a score threshold. `/actionable` and `/skill` do not use the papers with a score below it. `skill.min_score` uses the value of `actionable.min_score` when it is not set.
- `/actionable show` shows `ACTIONS.md` as a card in the terminal.
- `ACTIONS.md` has the title `Actions`, the same `Metadata` section as `IDEA.md`, and the actions in the `Action Space` section.
- `/extract <ids | all> show` shows paper summaries as cards in the terminal.
- `SUMMARY.md` has the same `Metadata` section as `IDEA.md`, after the title. The paper data stays in the front matter.
- `/evaluate <ids | all> show` shows paper evaluations as cards in the terminal.
- `EVALUATION.md` has the same `Metadata` section as `IDEA.md`, after the title. The paper id, the verdict and the score stay in the front matter.
- Pre-commit hooks in `.pre-commit-config.yaml`: ruff (lint and format), mypy, semgrep and gitleaks. Ruff and mypy settings are in `pyproject.toml`, and the tools are in the `dev` extra.
