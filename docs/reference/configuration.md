# Configuration

paperworld finds each setting in this order, and uses the first value it finds:

1. the project store (`/set` inside a project),
2. the global store (`/set` at the selection level, or `/set ... --global`),
3. the environment variable of the setting,
4. the default.

`/config` shows every setting, its value and its source.

## Settings

| Key | Environment variable | Default | Meaning |
| --- | --- | --- | --- |
| `base_url` | `PAPERWORLD_BASE_URL` | `https://api.openai.com/v1` | Address of the OpenAI-compatible endpoint. |
| `api_key_env` | – | `PAPERWORLD_API_KEY` | Name of the environment variable that holds the API key. |
| `model.default` | `PAPERWORLD_MODEL` | (not set) | Model for all tasks. Required. |
| `model.idea` | – | `model.default` | Model for `/idea`. |
| `model.query` | – | `model.default` | Model for `/query`. |
| `model.extract` | – | `model.default` | Model for `/extract`. |
| `model.evaluate` | – | `model.default` | Model for `/evaluate`. |
| `model.actionable` | – | `model.default` | Model for `/actionable`. |
| `model.skill` | – | `model.default` | Model for `/skill`. |
| `projects_dir` | `PAPERWORLD_PROJECTS_DIR` | `~/paperworld/projects` | Folder of the projects. |
| `search.max_results` | – | `20` | Number of arXiv results for `/search`. |
| `search.category` | – | (empty) | arXiv category added to every search, for example `cs.LG`. |
| `extract.max_chars` | – | `120000` | Largest number of PDF text characters sent to the model. |
| `actionable.min_score` | – | (not set) | Lowest evaluation score, 0 to 10, of a paper that `/actionable` uses. |
| `skill.min_score` | – | `actionable.min_score` | Lowest evaluation score, 0 to 10, of a paper that `/skill` uses. |

The global store is `settings.db` in `~/.config/paperworld`. Set
`PAPERWORLD_CONFIG_DIR` to use a different folder.

The start header uses 24-bit terminal colors. Set `NO_COLOR` to any value to
show it without colors. The header has no colors when the output is not a
terminal.

## Score thresholds

`/actionable` and `/skill` use the papers with the verdict `adopt` or `maybe`.
Set a score threshold to also remove the papers with a low score:

```
/set actionable.min_score 7
```

A paper with a score below 7 is not used. `ACTIONS.md` lists it in
`Not used`, with the score. The threshold is from 0 to 10. When it is not set,
the score does not remove papers.

`/skill` uses the same threshold, unless you set `skill.min_score`. Remove a
threshold with `/unset actionable.min_score`.

## The API key

paperworld never stores the API key. It reads the key from the environment
variable named by `api_key_env`:

```sh
export PAPERWORLD_API_KEY=sk-...
```

To switch keys from inside the shell, keep each key in its own variable and
change the name:

```
/set api_key_env OPENROUTER_API_KEY
```

`/set api_key ...` is refused.

## Endpoints

Any endpoint that speaks the OpenAI chat completions API works, for example
OpenAI, OpenRouter, a local Ollama or a vLLM server:

```
/set base_url http://localhost:11434/v1
/set model.default llama3.1
```

paperworld first asks for a JSON-schema answer. If the endpoint refuses, it
asks for a plain JSON object and puts the schema in the instructions.
