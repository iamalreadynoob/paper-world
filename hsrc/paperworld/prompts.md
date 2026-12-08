# `prompts.py`

Write the messages that go to the model for each document and mode.

- The document kinds are `idea`, `queries`, `summary`, `evaluation`, `actions` and `skill`.
- The modes are `create`, `edit`, `clear` and `append`.

## Module

**Arguments**

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `MODES` | tuple[str, ...] | Modes of a document command | `("create", "edit", "clear", "append")` |
| `SYSTEM` | str | Rules for all documents: answer with JSON only, be short, be concrete, do not invent facts | - |
| `GUIDES` | dict[str, str] | Instructions for each document kind | - |
| `EDIT_RULE` | str | Rule for `edit`: change only what the request asks, and keep all other content the same | - |
| `CLEAR_RULE` | str | Rule for `clear`: make the document again from the inputs, and do not repeat the earlier version | - |
| `APPEND_RULE` | str | Rule for `append`: give only new items, and do not repeat the items of the current document | - |

**Methods**

| Name | Scope | Returns | Description |
| --- | --- | --- | --- |
| `build_messages` | public | list[dict] | Return the system message and the user message for one request |

### `build_messages`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `kind` | str | Document kind, a key of `GUIDES` | - |
| `mode` | str | Mode, from `MODES` | - |
| `inputs` | str | Input text: the user text and the project files | - |
| `current` | str \| None | Current document as JSON text, for `edit`, `clear` and `append` | `None` |
| `instruction` | str \| None | Change request of the user, for `edit`, or the request for new items, for `append` | `None` |

#### Instructions

1. @VALIDATE(`kind` and `mode`, rules):
   1. `kind` is a key of `GUIDES`.
   2. `mode` is in `MODES`.
   3. If `mode` is `edit`, `clear` or `append`, `current` is not None.
   4. If `mode` is `edit` or `append`, `instruction` is not empty.
2. Set the system text to `SYSTEM`, then the guide of `kind`.
3. Set the user text to `inputs`.
4. If `mode` is `edit`, add the current document, the change request and `EDIT_RULE` to the user text.
5. If `mode` is `clear`, add the current document as the earlier version, and `CLEAR_RULE`, to the user text.
6. If `mode` is `append`, add the current document as items not to repeat, the request and `APPEND_RULE`, to the user text.
7. Return the system message and the user message.
