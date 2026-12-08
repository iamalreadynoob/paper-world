# Your first project

In this tutorial you go from an idea to a Claude Code skill. You need Python
3.11 or later, an API key for an OpenAI-compatible endpoint, and internet
access to arXiv.

## Install and configure

```sh
pip install -e .
export PAPERWORLD_API_KEY=sk-...
export PAPERWORLD_MODEL=gpt-4.1-mini
paperworld
```

paperworld starts with a header: a purple document logo next to the title
`PAPER WORLD` in pixel letters. Below them are the version, the author and
the release date of the version.

The prompt `paperworld>` shows the selection level. Check the settings:

```
paperworld> /config
```

## Create a project

Type a name. paperworld asks before it creates the project:

```
paperworld> rag-eval
Create project "rag-eval"? [y/N] y

Opened project rag-eval.

paperworld:rag-eval>
```

## Write the idea

```
paperworld:rag-eval> /idea I want a cheap way to evaluate retrieval-augmented generation answers without human labels
```

Open `IDEA.md` in the project folder. Read the evaluation criteria at the end:
the other steps use them. Ask for a change if something is wrong:

```
paperworld:rag-eval> /idea edit add a constraint: must run on a single GPU
```

## Find papers

```
paperworld:rag-eval> /query
paperworld:rag-eval> /search Q1 --max 10
paperworld:rag-eval> /download 1,2,4
```

`/query` shows the 10 queries of `QUERIES.md`. `/search Q1` runs the first one
on arXiv and shows numbered candidates. `/download` saves the PDF files of
the candidates you pick.

If you do not like the queries, write a new set with no repeated query:

```
paperworld:rag-eval> /query clear
```

## Read and judge the papers

```
paperworld:rag-eval> /extract all
paperworld:rag-eval> /evaluate all
paperworld:rag-eval> /papers
```

Each paper folder now has `SUMMARY.md` and `EVALUATION.md`. `/papers` shows
the verdict of each paper: `adopt`, `maybe` or `skip`.

## Turn the papers into actions

```
paperworld:rag-eval> /actionable
```

`ACTIONS.md` combines the `adopt` and `maybe` papers into a short synthesis
and a list of actions, each with a priority, an effort, and the papers it
comes from.

## Make the skill

```
paperworld:rag-eval> /skill rag-eval-guide
```

Copy `skills/rag-eval-guide/` into `.claude/skills/` of a repository, and
Claude Code can use what you learned from the papers.

Type `/exit` to close the project, and `/exit` again to leave paperworld.
