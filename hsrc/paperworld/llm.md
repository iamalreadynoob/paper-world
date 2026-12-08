# `llm.py`

Send requests to an OpenAI-compatible endpoint and get JSON data back.

- Ask for a JSON schema answer first. When the endpoint refuses the schema, ask for a JSON object answer and put the schema in the system message.
- `generate` sends the check errors back to the model, so that the model can correct its answer.

## Module

**Arguments**

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `MAX_ATTEMPTS` | int | Largest number of model answers for one document: one answer and two corrections | `3` |

**Methods**

| Name | Scope | Returns | Description |
| --- | --- | --- | --- |
| `parse_json_reply` | public | dict | Read a JSON object from the text of a model answer |
| `generate` | public | dict | Get JSON data from the model that passes a check |

### `parse_json_reply`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `text` | str | Text of the model answer | - |

#### Instructions

1. Remove the spaces at the start and at the end of `text`.
2. If the text is in a code fence, remove the fence lines.
3. Parse the text as JSON.
4. @GUARD(the result is a JSON object, `ValueError`).
5. Return the result.

### `generate`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `client` | Any | Model client with a `complete_json` method | - |
| `task` | str | Task name, for the model setting | - |
| `messages` | list[dict] | Chat messages for the model | - |
| `schema_name` | str | Name of the JSON schema | - |
| `schema` | dict | JSON schema of the answer | - |
| `check` | Callable[[dict], list[str]] | Function that returns the errors of an answer | - |

#### Instructions

1. Copy `messages`, so that the caller list does not change.
2. For each attempt, up to `MAX_ATTEMPTS` attempts:
   1. Get the data from `client.complete_json` with `task`, the messages, `schema_name` and `schema`.
   2. If `complete_json` raises `ValueError`, use the error message as the list of errors.
   3. Otherwise, get the list of errors from `check`.
   4. If the list of errors is empty, return the data.
   5. Add the answer of the model and a user message with the errors to the messages. Ask for the full corrected JSON.
3. Raise `FormatError` with `schema_name` and the last list of errors.

## class `LLMClient`

Send chat requests to the OpenAI-compatible endpoint of the settings.

**Arguments**

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `settings` | Settings | Settings with `base_url`, `api_key_env` and the models | - |
| `store` | Store \| None | Store that records the token counts, or None | - |

**Methods**

| Name | Scope | Returns | Description |
| --- | --- | --- | --- |
| `__init__` | public | None | Keep the settings and the store |
| `complete_json` | public | dict | Send one request and return the JSON object of the answer |
| `_openai` | private | Any | Make the OpenAI client one time, then use it again |

### `__init__`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `settings` | Settings | Settings | - |
| `store` | Store \| None | Store for the token counts | `None` |

#### Instructions

1. Set `self.settings` and `self.store`.
2. Set `self._client` to None and `self._schema_mode` to true.

### `complete_json`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `task` | str | Task name, for the model setting | - |
| `messages` | list[dict] | Chat messages | - |
| `schema_name` | str | Name of the JSON schema | - |
| `schema` | dict | JSON schema of the answer | - |

#### Instructions

1. Get the model from `Settings.model_for` with `task`.
2. If `self._schema_mode` is true:
   1. Send the messages with the response format `json_schema`, `schema_name` and `schema`.
   2. If the endpoint refuses the request, set `self._schema_mode` to false.
3. If `self._schema_mode` is false:
   1. Add the schema as text to the system message.
   2. Send the messages with the response format `json_object`.
4. If the endpoint gives an error, raise `PaperWorldError` with the error.
5. If the store is not None, record the token counts with `Store.log_llm_call`.
6. Return the data from `parse_json_reply` with the text of the answer.

### `_openai`

#### Arguments

None.

#### Instructions

1. If `self._client` is None, make an `openai.OpenAI` client with the setting `base_url` and `Settings.api_key`.
2. Return `self._client`.
