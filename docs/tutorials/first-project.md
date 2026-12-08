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

Look at the idea as a card in the terminal, or open `IDEA.md` in the project
folder. Read the evaluation criteria at the end: the other steps use them.

```
paperworld:rag-eval> /idea show
```

The card tells how many open questions the idea has. List them, and answer
them one at a time. paperworld removes each answered question and updates the
rest of the idea with your answer:

```
paperworld:rag-eval> /idea questions
paperworld:rag-eval> /idea answer 1 we have one A100 GPU with 40 GB
```

Ask for a change if something is wrong:

```
paperworld:rag-eval> /idea edit add a constraint: must run on a single GPU
```

## Find papers

```
paperworld:rag-eval> /query create
paperworld:rag-eval> /search Q1 --max 10
paperworld:rag-eval> /download 1,2,4
```

`/query create` writes the 10 queries of `QUERIES.md`. `/search Q1` runs the
first one on arXiv and shows numbered candidates. `/download` saves the PDF
files of the candidates you pick. To save all candidates, type
`/download all`.

To get more queries, run `/query create` again, with an optional text.
paperworld adds 10 new queries after the old ones, with no repeated query.
Each query has the date when it was added:

```
paperworld:rag-eval> /query create focus on judge models
```

Look at all the queries as a card in the terminal:

```
paperworld:rag-eval> /query show
```

If you do not like the queries at all, replace them with a new set:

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

Read a summary and an evaluation as cards in the terminal. Give the paper number from
`/papers`, its id, or `all`:

```
paperworld:rag-eval> /extract 1 show
paperworld:rag-eval> /evaluate 1 show
```

The evaluation card shows the verdict, the score, and the fit of the paper
for each criterion of the idea.

## Turn the papers into actions

```
paperworld:rag-eval> /actionable
```

`ACTIONS.md` combines the `adopt` and `maybe` papers into a short synthesis
and an action space: a list of actions, each with a priority, an effort, and
the papers it comes from. Look at them as a card in the terminal:

```
paperworld:rag-eval> /actionable show
```

To use only the papers with a high score, set a threshold, and make the
actions again:

```
paperworld:rag-eval> /set actionable.min_score 7
paperworld:rag-eval> /actionable clear
```

A paper with a score below 7 goes to `Not used`. `/skill` uses the same
threshold.

## Make the skill

```
paperworld:rag-eval> /skill rag-eval-guide
```

Copy `skills/rag-eval-guide/` into `.claude/skills/` of a repository, and
Claude Code can use what you learned from the papers.

Type `/exit` to close the project, and `/exit` again to leave paperworld.
