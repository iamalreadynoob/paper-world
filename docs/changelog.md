# Changelog

All notable changes to this project are in this file. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project
uses [Semantic Versioning](https://semver.org/).

## Unreleased

### Added

- Interactive shell `paperworld` with two levels: project selection (`/list`, open or create a project by name, `/exit` to quit) and an open project (`/exit` to go back).
- `/idea` writes `IDEA.md` from your project description, with evaluation criteria.
- `/query` writes `QUERIES.md`: 10 search queries, each also in arXiv syntax.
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
- Pre-commit hooks in `.pre-commit-config.yaml`: ruff (lint and format), mypy, semgrep and gitleaks. Ruff and mypy settings are in `pyproject.toml`, and the tools are in the `dev` extra.
