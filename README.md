<p align="center">
  <img src="assets/banner.svg" alt="Paper World" width="560">
</p>

<p align="center">
  <b>From a project idea to papers, evaluations, actions and a Claude Code skill.</b>
</p>

<p align="center">
  <a href="docs/changelog.md"><img src="https://img.shields.io/badge/version-1.0.0-9d5ce6" alt="Version 1.0.0"></a>
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/python-3.11%2B-3776ab?logo=python&logoColor=white" alt="Python 3.11+"></a>
  <a href="docs/reference/configuration.md"><img src="https://img.shields.io/badge/LLM-OpenAI--compatible-412991" alt="OpenAI-compatible LLM"></a>
  <a href="https://arxiv.org/"><img src="https://img.shields.io/badge/papers-arXiv-b31b1b?logo=arxiv&logoColor=white" alt="Papers from arXiv"></a>
  <a href="https://docs.claude.com/en/docs/claude-code/skills"><img src="https://img.shields.io/badge/output-Claude%20Code%20skill-d97757?logo=claude&logoColor=white" alt="Output: Claude Code skill"></a>
  <br>
  <a href="https://github.com/astral-sh/ruff"><img src="https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json" alt="Ruff"></a>
  <a href="https://mypy-lang.org/"><img src="https://img.shields.io/badge/types-mypy-2a6db2" alt="Checked with mypy"></a>
  <a href="https://pre-commit.com/"><img src="https://img.shields.io/badge/pre--commit-enabled-brightgreen?logo=pre-commit&logoColor=white" alt="pre-commit enabled"></a>
</p>

Paper World is an interactive research agent for your project ideas. You
describe an idea. Paper World writes search queries, finds papers on arXiv,
downloads them, summarizes them, judges them against your idea, collects the
actions they suggest, and packages everything as a Claude Code skill.

```
idea ─▶ queries ─▶ arXiv search ─▶ PDF files ─▶ summaries ─▶ evaluations ─▶ actions ─▶ Claude Code skill
```

Every result is a Markdown file with a fixed format. You can read it, edit it
by hand, or ask Paper World to edit it or write it again. Paper World works
with any OpenAI-compatible endpoint: you choose the endpoint, the key and the
models.

## Features

- **An interactive shell** with two levels: the project selection, and an open
  project. Each command starts with `/`.
- **An idea document** (`IDEA.md`) with a problem, a goal, a scope, open
  questions and evaluation criteria. Answer the open questions one at a time,
  and Paper World updates the idea.
- **Search queries** (`QUERIES.md`), each in plain text and in arXiv syntax.
  Add more queries at any time, with no repeated query.
- **Paper search and download** from arXiv. You can also add papers from a
  local PDF file, an arXiv id or link, a DOI or a URL.
- **A summary and an evaluation for each paper.** The evaluation gives a
  verdict (`adopt`, `maybe` or `skip`), a score from 0 to 10, and the fit of
  the paper for each criterion of the idea.
- **An action space** (`ACTIONS.md`): a synthesis across the useful papers,
  and a list of actions, each with a priority, an effort and its source papers.
  A score threshold can remove the papers with a low score.
- **A Claude Code skill** made from the project, with a reference file for
  each source paper.
- **Strict formats.** Paper World checks each document when it reads it back.
  Each document has a `Metadata` section with the format version, the models,
  the tokens used, and the times of creation and of the last update.
- **Cards in the terminal.** `show` shows each document as a card.

## Requirements

- Python 3.11 or later
- An API key for an OpenAI-compatible endpoint (OpenAI, OpenRouter, Ollama,
  vLLM and others)
- Internet access to arXiv

## Install

```sh
git clone https://github.com/iamalreadynoob/paper-world.git
cd paper-world
pip install -e .
```

Or with [uv](https://docs.astral.sh/uv/):

```sh
uv sync
uv run paperworld
```

## Configure

Paper World reads the API key from an environment variable. It never stores
the key.

```sh
export PAPERWORLD_API_KEY=sk-...
export PAPERWORLD_MODEL=gpt-4.1-mini
paperworld
```

To keep the values in a file, copy `.env.example` to `.env`, fill in the
values, and load the file before you start Paper World:

```sh
set -a; source .env; set +a
paperworld
```

To use a different endpoint, set its address and a model:

```
paperworld> /set base_url http://localhost:11434/v1
paperworld> /set model.default llama3.1
```

`/config` shows all settings, their values and where each value comes from.

## Quick start

```
paperworld> rag-eval
Create project "rag-eval"? [y/N] y

paperworld:rag-eval> /idea I want a cheap way to evaluate RAG answers without human labels
paperworld:rag-eval> /idea show
paperworld:rag-eval> /query create
paperworld:rag-eval> /search Q1 --max 10
paperworld:rag-eval> /download all
paperworld:rag-eval> /extract all
paperworld:rag-eval> /evaluate all
paperworld:rag-eval> /papers
paperworld:rag-eval> /actionable
paperworld:rag-eval> /skill rag-eval-guide
```

Copy `skills/rag-eval-guide/` into `.claude/skills/` of a repository, and
Claude Code can use what you learned from the papers.

Type `/exit` to close the project, and `/exit` again to leave Paper World.

## Commands

| Command | Result |
| --- | --- |
| `/idea <text>` | Write `IDEA.md` from your project description. |
| `/idea show` · `questions` · `answer <n> <answer>` | Show the idea, list its open questions, or answer one. |
| `/query create [<text>]` | Write 10 search queries, or add 10 new ones. |
| `/query show` | Show all queries as a card. |
| `/search <Qn \| text> [--max N] [--category C] [--since YEAR]` | Search arXiv and show numbered candidates. |
| `/download <n,n,...> \| all` | Download the candidates you pick, or all of them. |
| `/add <ref> [--kind pdf\|arxiv\|doi\|url]` | Add a paper from a PDF file, an arXiv id or link, a DOI or a URL. |
| `/papers` | Show the papers and the state of their documents. |
| `/extract <ids \| all> [show]` | Write or show the summaries of papers. |
| `/evaluate <ids \| all> [show]` | Write or show the evaluations of papers. |
| `/actionable [show]` | Write or show `ACTIONS.md`. |
| `/skill [<name>]` | Write a Claude Code skill to `skills/<name>/`. |
| `/set`, `/unset`, `/config` | Change and show the settings. |
| `/open` | Open the project folder in your file manager. |
| `/help` | Show the commands of the current level. |

The document commands also accept `edit <request>`, to change a document as
you tell, and `clear`, to write it again with new wording. For example:

```
paperworld:rag-eval> /idea edit add a constraint: must run on a single GPU
paperworld:rag-eval> /actionable clear
```

See [docs/reference/commands.md](docs/reference/commands.md) for all commands.

## Settings

| Key | Default | Meaning |
| --- | --- | --- |
| `base_url` | `https://api.openai.com/v1` | Address of the OpenAI-compatible endpoint. |
| `api_key_env` | `PAPERWORLD_API_KEY` | Name of the environment variable that holds the API key. |
| `model.default` | (not set) | Model for all tasks. Required. |
| `model.<task>` | `model.default` | Model for one task: `idea`, `query`, `extract`, `evaluate`, `actionable` or `skill`. |
| `projects_dir` | `~/paperworld/projects` | Folder of the projects. |
| `search.max_results` | `20` | Number of arXiv results for `/search`. |
| `search.category` | (empty) | arXiv category added to every search, for example `cs.LG`. |
| `extract.max_chars` | `120000` | Largest number of PDF text characters sent to the model. |
| `actionable.min_score` | (not set) | Lowest score, 0 to 10, of a paper that `/actionable` uses. |
| `skill.min_score` | `actionable.min_score` | Lowest score, 0 to 10, of a paper that `/skill` uses. |

Settings set inside a project apply only to that project. Add `--global` to
change them for all projects. See
[docs/reference/configuration.md](docs/reference/configuration.md).

## Project folder

```
~/paperworld/projects/rag-eval/
├── IDEA.md
├── QUERIES.md
├── ACTIONS.md
├── papers/
│   └── arxiv-2401.12345/
│       ├── paper.pdf
│       ├── SUMMARY.md
│       └── EVALUATION.md
├── skills/
│   └── rag-eval-guide/
│       ├── SKILL.md
│       └── references/
└── .paperworld/
    └── state.db
```

See [docs/reference/file-formats.md](docs/reference/file-formats.md) for the
format of each document.

## Documentation

The `docs/` folder has a tutorial, an explanation of the architecture, and the
reference pages. Build the HTML pages with Sphinx:

```sh
pip install -r docs/requirements.txt
python -m sphinx -b html docs docs/_build/html
```

## Development

```sh
uv sync --extra dev
uv run pre-commit install
uv run pytest
uv run ruff check src tests
uv run mypy src
```

The pre-commit hooks run ruff, mypy, semgrep and gitleaks.

## Changelog

See [docs/changelog.md](docs/changelog.md).
