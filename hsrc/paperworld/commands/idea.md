# `idea.py`

The `/idea` command: make, edit, clear and show `IDEA.md`, and answer its open questions.

- `/idea <text>` makes `IDEA.md` from the project description of the user.
- `/idea edit <request>` and `/idea clear` use the shared engine.
- `/idea show` shows the idea as a card. The card does not list the open questions. It tells the number of open questions, and the command that lists them.
- `/idea questions` lists the open questions with their numbers.
- `/idea answer <n> <answer>` sends the answer of open question `n` to the model. The model removes the question, and changes the other parts of the idea to agree with the answer.
- Each write updates the metadata of `IDEA.md`: the models, the total tokens and the update time. `/idea clear` keeps the time of creation and adds to the tokens.

## Module

**Arguments**

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `INPUT_KEY` | str | Key of the saved project description in the store | `"idea.text"` |
| `TASK` | str | Task of the model requests, for the model setting | `"idea"` |
| `ANSWER_REQUEST` | str | Change request for the model, with the fields `question` and `answer` | - |

**Methods**

| Name | Scope | Returns | Description |
| --- | --- | --- | --- |
| `idea_path` | public | Path | Return the path of `IDEA.md` |
| `load_idea` | public | dict \| None | Read `IDEA.md`, or return None |
| `require_idea` | public | dict | Read `IDEA.md`, which must exist |
| `description` | public | str | Return the project description for the model |
| `save_idea` | public | None | Add the metadata to idea data, and write `IDEA.md` |
| `idea_card` | public | str | Write idea data as a card for the terminal |
| `run` | public | None | Run the `/idea` command |
| `show_idea` | public | None | Show `IDEA.md` as a card |
| `list_questions` | public | None | Show the open questions of `IDEA.md` with their numbers |
| `answer_question` | public | None | Answer one open question, and update `IDEA.md` with the answer |

### `idea_path`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `project` | Project | Open project | - |

#### Instructions

1. Return the path of `IDEA.md` in the project folder.

### `load_idea`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `project` | Project | Open project | - |

#### Instructions

1. Return the data from `read_document` with `idea_path` and the kind `idea`.

### `require_idea`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `project` | Project | Open project | - |

#### Instructions

1. Get the data with `load_idea`.
2. @GUARD(the data is not None, `UsageError`: `IDEA.md` does not exist yet; make it with `/idea <text>`).
3. Return the data.

### `description`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `project` | Project | Open project | - |

#### Instructions

1. Return the text saved under `INPUT_KEY` with `Store.get_input`. If there is no saved text, return the text of `IDEA.md`.

### `save_idea`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `ctx` | Context | Command context | - |
| `data` | dict | Idea data from the model | - |
| `previous` | dict \| None | Data of the old `IDEA.md`, or None for a new file | - |
| `first_call` | int | Id from `Store.last_llm_call` before the model requests | - |

#### Instructions

1. Get the project with `Context.require_project`.
2. Set the `metadata` of `data` from `make_metadata` with `TASK`, the metadata of `previous` or None, `first_call` and `paperworld.formats.idea.FORMAT_VERSION`.
3. Write `data` to `idea_path` with `write_document`, with the hash of `description`.

### `idea_card`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `data` | dict | Idea data, with `metadata` | - |
| `width` | int | Width of the card, in characters | - |
| `color` | bool | True to add terminal colors | - |

#### Instructions

1. Make the header:
   1. The title.
   2. `Format v<version> · <models> · <tokens> tokens`, with a comma between each group of three digits of the tokens.
   3. `Created <created> · Updated <updated>`.
2. Make the sections, in this order:
   1. `Problem` and `Goal`: the paragraph, with no marker.
   2. `In scope`, `Out of scope` and `Constraints`: each item with the marker `• `. An empty list gives the text `None.`.
   3. `Key concepts`: each `<term>: <definition>`, with the marker `• `.
   4. `Evaluation criteria`: each `<name>: <description>`, with the criterion id and two spaces as the marker.
3. Make the footer from the number of open questions:
   1. 0: `No open questions.`
   2. 1: `You have 1 open question. View it with /idea questions.`
   3. More: `You have <n> open questions. View them with /idea questions.`
4. Return the card from `paperworld.textui.format_card` with the header, the sections, the footer, `width` and `color`.

### `run`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `ctx` | Context | Command context | - |
| `args` | list[str] | Command arguments | - |

#### Instructions

1. Get the project with `Context.require_project`.
2. If the first argument is `show`, `questions` or `answer`, run `show_idea`, `list_questions` or `answer_question` with the other arguments, and stop.
3. Get the mode and the text with `parse_mode`.
4. If the mode is `create`:
   1. @GUARD(the text is not empty, `UsageError`: describe the project idea).
   2. Save the text under `INPUT_KEY` with `Store.set_input`.
5. Get the old data with `load_idea`.
6. Get the first call with `Store.last_llm_call`.
7. Make the inputs from `description`.
8. Get the data from `produce` with `idea`, the mode, `idea_path`, the inputs, `paperworld.formats.idea.check`, and the text as the change request for `edit`.
9. Save the data with `save_idea`.
10. Tell the user the path of the file and the number of evaluation criteria.

### `show_idea`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `ctx` | Context | Command context | - |
| `args` | list[str] | Other arguments of `/idea show` | - |

#### Instructions

1. @GUARD(`args` is empty, `UsageError`: `show` takes no other words).
2. Get the data with `require_idea`.
3. Show the card from `idea_card`, with `paperworld.textui.card_width` and `paperworld.banner.use_color`.

### `list_questions`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `ctx` | Context | Command context | - |
| `args` | list[str] | Other arguments of `/idea questions` | - |

#### Instructions

1. @GUARD(`args` is empty, `UsageError`: `questions` takes no other words).
2. Get the open questions with `require_idea`.
3. If there are no open questions, tell the user that `IDEA.md` has no open questions, and stop.
4. Show `Open questions:`, then each question with its number, from 1.
5. Show the hint `Answer one with /idea answer <n> <answer>.`

### `answer_question`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `ctx` | Context | Command context | - |
| `args` | list[str] | Other arguments of `/idea answer`: the number, then the answer | - |

#### Instructions

1. @GUARD(`args` has a number and an answer, `UsageError`: use `/idea answer <n> <answer>`).
2. Get the old data with `require_idea`.
3. @GUARD(the number is an open question number, `UsageError`: there is no open question with this number; see `/idea questions`).
4. Get the first call with `Store.last_llm_call`.
5. Make the change request from `ANSWER_REQUEST`, with the question and the answer.
6. Get the data from `produce` with `idea`, `edit`, `idea_path`, the inputs from `description`, a check, and the change request.
   1. The check gives the errors of `paperworld.formats.idea.check`.
   2. The check adds an error when the answered question is still in `open_questions`.
7. Save the data with `save_idea`.
8. Tell the user the number of the answered question, and the number of open questions that stay.
