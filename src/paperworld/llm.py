"""Send requests to an OpenAI-compatible endpoint and get JSON data back.

The client asks for a JSON schema answer first. When the endpoint refuses the
schema, it asks for a JSON object answer and puts the schema in the system
message. ``generate`` sends the check errors back to the model, so that the
model can correct its answer.
"""

from __future__ import annotations

import json
from collections.abc import Callable
from typing import TYPE_CHECKING, Any

from paperworld.errors import FormatError, PaperWorldError

if TYPE_CHECKING:
    from paperworld.config import Settings
    from paperworld.store import Store

MAX_ATTEMPTS: int = 3


def parse_json_reply(text: str) -> dict:
    """Read a JSON object from the text of a model answer.

    Args:
        text: Text of the model answer, with or without a code fence.

    Returns:
        The JSON object.

    Raises:
        ValueError: The text is not a JSON object.

    >>> parse_json_reply('```json\\n{"a": 1}\\n```')
    {'a': 1}
    """
    text = (text or "").strip()
    if text.startswith("```"):
        lines = text.splitlines()[1:]
        if lines and lines[-1].strip().startswith("```"):
            lines = lines[:-1]
        text = "\n".join(lines)
    try:
        data = json.loads(text)
    except json.JSONDecodeError as error:
        raise ValueError(f"The answer is not valid JSON: {error}") from error
    if not isinstance(data, dict):
        raise ValueError("The answer is not a JSON object.")
    return data


def generate(
    client: Any,
    task: str,
    messages: list[dict],
    schema_name: str,
    schema: dict,
    check: Callable[[dict], list[str]],
) -> dict:
    """Get JSON data from the model that passes a check.

    Args:
        client: Model client with a ``complete_json`` method.
        task: Task name, for the model setting.
        messages: Chat messages for the model.
        schema_name: Name of the JSON schema.
        schema: JSON schema of the answer.
        check: Function that returns the errors of an answer.

    Returns:
        The first answer with no errors.

    Raises:
        FormatError: No answer passed the check in ``MAX_ATTEMPTS`` attempts.
    """
    messages = list(messages)
    errors: list[str] = []
    for _ in range(MAX_ATTEMPTS):
        try:
            data = client.complete_json(task, messages, schema_name, schema)
        except ValueError as error:
            errors = [str(error)]
            data = None
        else:
            errors = check(data)
            if not errors:
                return data
        answer = json.dumps(data, ensure_ascii=False) if data is not None else "(no JSON)"
        listed = "\n".join(f"- {error}" for error in errors)
        messages.append({"role": "assistant", "content": answer})
        messages.append(
            {
                "role": "user",
                "content": f"The JSON has these errors:\n{listed}\n"
                "Return the full corrected JSON object, and nothing else.",
            }
        )
    raise FormatError(schema_name, errors)


class LLMClient:
    """Send chat requests to the OpenAI-compatible endpoint of the settings.

    Args:
        settings: Settings with ``base_url``, ``api_key_env`` and the models.
        store: Store that records the token counts, or None.
    """

    def __init__(self, settings: Settings, store: Store | None = None) -> None:
        self.settings = settings
        self.store = store
        self._client: Any = None
        self._schema_mode = True

    def complete_json(
        self, task: str, messages: list[dict], schema_name: str, schema: dict
    ) -> dict:
        """Send one request and return the JSON object of the answer.

        Args:
            task: Task name, for the model setting.
            messages: Chat messages.
            schema_name: Name of the JSON schema.
            schema: JSON schema of the answer.

        Returns:
            The JSON object of the answer.

        Raises:
            ValueError: The answer is not a JSON object.
            PaperWorldError: The endpoint gives an error.
        """
        import openai

        model = self.settings.model_for(task)
        client = self._openai()
        response = None
        try:
            if self._schema_mode:
                try:
                    response = client.chat.completions.create(
                        model=model,
                        messages=messages,
                        response_format={
                            "type": "json_schema",
                            "json_schema": {
                                "name": schema_name.replace(".", "_"),
                                "schema": schema,
                            },
                        },
                    )
                except openai.BadRequestError:
                    self._schema_mode = False
            if response is None:
                system = (
                    "\n\nAnswer with one JSON object that obeys this JSON schema:\n"
                    + json.dumps(schema)
                )
                patched = [dict(message) for message in messages]
                patched[0]["content"] = patched[0]["content"] + system
                response = client.chat.completions.create(
                    model=model,
                    messages=patched,
                    response_format={"type": "json_object"},
                )
        except openai.OpenAIError as error:
            raise PaperWorldError(f"The model endpoint gave an error: {error}") from error
        usage = getattr(response, "usage", None)
        if self.store is not None and usage is not None:
            self.store.log_llm_call(
                task, model, usage.prompt_tokens or 0, usage.completion_tokens or 0
            )
        return parse_json_reply(response.choices[0].message.content or "")

    def _openai(self) -> Any:
        if self._client is None:
            import openai

            self._client = openai.OpenAI(
                base_url=self.settings.get("base_url"), api_key=self.settings.api_key()
            )
        return self._client
