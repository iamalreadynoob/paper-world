# Shell commands

Start the shell with `paperworld` (or `python -m paperworld`). The shell has
two levels. The prompt shows where you are. An empty line separates each
command from its output, and the output from the next prompt.

## Selection level

Prompt: `paperworld>`

| Command | Effect |
| --- | --- |
| `/list` | Show the numbered list of projects in `projects_dir`. |
| `<name>` or `<number>` | Open the project. An unknown name asks `Create project "<name>"? [y/N]` first. Names use letters, digits, `.`, `_` and `-`. |
| `/set <key> <value>` | Change a global setting. |
| `/unset <key>` | Remove a global setting. |
| `/config` | Show all settings, their values and where each value comes from. |
| `/clear` | Clear the screen. |
| `/help` | Show the commands of this level. |
| `/exit` | Stop paperworld. |

## Project level

Prompt: `paperworld:<name>>`

| Command | Result |
| --- | --- |
| `/idea <text>` | Write `IDEA.md` from your project description. |
| `/idea show` | Show `IDEA.md` as a card. The card gives the number of open questions, not the questions. |
| `/idea questions` | Show the numbered open questions of `IDEA.md`. |
| `/idea answer <n> <answer>` | Answer open question `n`. The model removes the question from `IDEA.md` and updates the other parts of the idea to agree with the answer. |
| `/query create [<text>]` | Write `QUERIES.md`: 10 search queries from `IDEA.md` and the optional text. Without `IDEA.md`, the text is required. When `QUERIES.md` exists, add 10 new queries after the old ones, with no repeated query. |
| `/query show` | Show all queries of `QUERIES.md` as a card: the text, the arXiv query, the criteria and the date when each query was added. |
| `/search <Qn \| text> [--max N] [--category C] [--since YEAR]` | Search arXiv with a query from `QUERIES.md` (`Q3`) or a text. Shows numbered candidates. |
| `/download <n,n,...>` | Download the candidates with these numbers into the project. |
| `/download all` | Download all candidates of the last search into the project. |
| `/add <ref> [--kind pdf\|arxiv\|doi\|url]` | Add a paper from a local PDF, an arXiv id or link, a DOI or a URL. Without `--kind`, paperworld detects the kind. |
| `/add <pdf> --to <id>` | Attach a local PDF file to a paper with the status `needs-pdf`. |
| `/papers` | Show the papers, their PDF status, and the state of their summary and evaluation (`-`, `ok`, `stale`, or the verdict). |
| `/extract <ids \| all>` | Write `papers/<id>/SUMMARY.md` for the papers. Existing summaries are skipped. |
| `/extract <ids \| all> show` | Show the summaries of the papers as cards. |
| `/evaluate <ids \| all>` | Write `papers/<id>/EVALUATION.md`: the paper judged against `IDEA.md`. |
| `/evaluate <ids \| all> show` | Show the evaluations of the papers as cards. |
| `/actionable` | Write `ACTIONS.md` from the papers with the verdict `adopt` or `maybe`. When `actionable.min_score` is set, a paper with a lower score is not used. |
| `/actionable show` | Show `ACTIONS.md` as a card: the synthesis, the action space, the conflicts and the papers not used, with the number of actions for each priority. |
| `/skill [<name>]` | Write a Claude Code skill to `skills/<name>/`. When `skill.min_score` or `actionable.min_score` is set, a paper with a lower score is not used. |
| `/set <key> <value> [--global]` | Change a project setting, or a global one with `--global`. |
| `/unset <key> [--global]` | Remove a project setting, or a global one with `--global`. |
| `/config` | Show all settings. |
| `/open` | Open the project folder in the file manager of your system. |
| `/list` | Show the projects. |
| `/clear` | Clear the screen. The project stays open. |
| `/help` | Show the commands of this level. |
| `/exit` | Close the project and go back to the selection level. |

Paper selections (`<ids>`) are paper ids or numbers from `/papers`,
separated by commas, for example `1,3` or `arxiv-2401.12345`.

## Edit and clear

The five documents accept the same two requests:

| Document | Edit | Clear |
| --- | --- | --- |
| `IDEA.md` | `/idea edit <request>` | `/idea clear` |
| `QUERIES.md` | `/query edit <request>` | `/query clear` |
| `SUMMARY.md` | `/extract <id> edit <request>` | `/extract <id> clear` |
| `EVALUATION.md` | `/evaluate <id> edit <request>` | `/evaluate <id> clear` |
| `ACTIONS.md` | `/actionable edit <request>` | `/actionable clear` |

- **edit** changes only what you ask for and keeps the rest.
- **clear** writes the document again from the same inputs, and must not
  repeat the old version: new queries, new wording and new angles, with the
  facts unchanged. The old version is not kept.
- A new document is made only when none exists. To replace one, use `edit` or
  `clear`. `QUERIES.md` is different: `/query create` adds 10 new queries to
  it, and keeps the old queries. `/query clear` replaces all queries.
- The `/clear` command is a different thing: it clears only the screen, and
  changes no document.
