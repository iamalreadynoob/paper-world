"""Write the messages that go to the model for each document and mode.

The document kinds are ``idea``, ``queries``, ``summary``, ``evaluation``,
``actions`` and ``skill``. The modes are ``create``, ``edit``, ``clear``
and ``append``.
"""

from __future__ import annotations

from paperworld.errors import UsageError

MODES: tuple[str, ...] = ("create", "edit", "clear", "append")

SYSTEM: str = (
    "You are a research assistant that turns papers into knowledge a builder can act on.\n"
    "Rules:\n"
    "- Answer with one JSON object that obeys the given JSON schema, and nothing else.\n"
    "- Each string is one line of plain text. Do not use Markdown inside strings.\n"
    "- Be short, concrete and specific. Prefer numbers, names and steps over general words.\n"
    "- Do not invent facts. Use only the given inputs. When a fact is not in the inputs, "
    "say that it is unknown.\n"
)

GUIDES: dict[str, str] = {
    "idea": (
        "Task: write a project idea document from the user's description.\n"
        "- title: a short name of the project.\n"
        "- problem, goal: one paragraph each.\n"
        "- in_scope, out_of_scope, constraints, open_questions: short items.\n"
        "- key_concepts: the terms a reader must know, each with a one-line definition.\n"
        "- criteria: 3 to 7 evaluation criteria with ids C1, C2, ... in order. Each tells "
        "what a paper must show to be useful for this project. A name has no ':'.\n"
    ),
    "queries": (
        "Task: write different search queries for scientific papers.\n"
        "- ids: Q1, Q2, ... in order. A new document has exactly 10 queries, Q1 to Q10.\n"
        "- text: a plain-language query.\n"
        "- arxiv_query: the same need in arXiv API syntax, with field prefixes such as "
        "ti:, abs:, cat: and AND/OR/ANDNOT, phrases in double quotes, no backticks.\n"
        "- criteria: the ids of the idea criteria that the query serves, or an empty list "
        "when there is no idea.\n"
        "- Cover different angles: methods, evaluations, surveys, failure cases, "
        "related fields.\n"
    ),
    "summary": (
        "Task: summarize one paper in the shortest form that a builder can act on.\n"
        "- title: the paper title.\n"
        "- tldr: 3 sentences or fewer.\n"
        "- problem, method: one paragraph each.\n"
        "- key_results: claims with their numbers or metrics; a claim has no ': '.\n"
        "- limitations: short items.\n"
        "- techniques: reusable techniques: name, how it works, when to use it.\n"
        "Do not judge the paper against any project. Summarize only what the paper says.\n"
    ),
    "evaluation": (
        "Task: judge one paper for the project idea, from the paper summary.\n"
        "- verdict: adopt (use it), maybe (partly useful) or skip (not useful).\n"
        "- score: 0 to 10.\n"
        "- verdict_text: one paragraph with the reason.\n"
        "- criteria: one row for each criterion of the idea, in the same order, with fit "
        "0 (no), 1 (partly) or 2 (yes) and a one-line reason.\n"
        "- strengths, risks: for this idea, not in general.\n"
        "- take: the concrete things to take from the paper into the project.\n"
    ),
    "actions": (
        "Task: combine the useful papers into actions for the project idea.\n"
        "- synthesis: 1 to 10 findings across papers. Each has the ids of its source "
        "papers.\n"
        "- actions: ids A1, A2, ... in order. title: an imperative sentence. priority: "
        "high, medium or low. effort: S, M or L. criteria: idea criterion ids. sources: "
        "paper ids. why, how: one line each. comment: your view of the action for this "
        "idea.\n"
        "- conflicts: places where papers disagree, and how to decide.\n"
        "- not_used: each paper that is not a source, with the given reason.\n"
        "Use only the given paper ids.\n"
    ),
    "skill": (
        "Task: write a Claude Code skill that teaches an agent what the papers teach "
        "for this project.\n"
        "- name: lowercase words joined with '-', 64 characters or fewer.\n"
        "- description: what the skill does and when to use it, 1024 characters or "
        "fewer.\n"
        "- body: the Markdown instructions of SKILL.md, without front matter. Start with "
        "a '# ' title. Give the steps and rules from the actions. Point to the "
        "reference files by their relative paths (references/...) for details.\n"
        "The body may have several lines and Markdown.\n"
    ),
}

EDIT_RULE: str = (
    "Apply the change request to the current document. Change only what the request "
    "asks. Keep all other content exactly the same. Return the full document as JSON."
)

CLEAR_RULE: str = (
    "Write the document again from the inputs. Do not repeat the earlier version: use "
    "new wording, new angles and new items, while the facts stay true to the inputs. "
    "Return the full document as JSON."
)

APPEND_RULE: str = (
    "Write only new items that the current document does not have. Do not repeat its "
    "items: use new wording and new angles, while the facts stay true to the inputs. "
    "Return only the new items as JSON, in the same structure."
)


def build_messages(
    kind: str,
    mode: str,
    inputs: str,
    current: str | None = None,
    instruction: str | None = None,
) -> list[dict]:
    """Return the system message and the user message for one request.

    Args:
        kind: Document kind, a key of ``GUIDES``.
        mode: Mode, from ``MODES``.
        inputs: Input text: the user text and the project files.
        current: Current document as JSON text, for ``edit``, ``clear`` and
            ``append``.
        instruction: Change request of the user, for ``edit``, or the request
            for new items, for ``append``.

    Returns:
        A list with the system message and the user message.

    Raises:
        UsageError: The kind, the mode or the arguments of the mode are not correct.
    """
    errors = []
    if kind not in GUIDES:
        errors.append(f"unknown document kind {kind!r}")
    if mode not in MODES:
        errors.append(f"unknown mode {mode!r}")
    if mode in ("edit", "clear", "append") and current is None:
        errors.append(f"mode {mode} needs the current document")
    if mode in ("edit", "append") and not instruction:
        errors.append(f"mode {mode} needs a request")
    if errors:
        raise UsageError("; ".join(errors))

    user = inputs
    if mode == "edit":
        user += (
            f"\n\nCurrent document (JSON):\n{current}\n\nChange request:\n{instruction}\n\n"
            + EDIT_RULE
        )
    elif mode == "clear":
        user += f"\n\nEarlier version (JSON), do not repeat it:\n{current}\n\n" + CLEAR_RULE
    elif mode == "append":
        user += (
            f"\n\nCurrent document (JSON), do not repeat its items:\n{current}\n\n"
            f"Request:\n{instruction}\n\n" + APPEND_RULE
        )
    return [
        {"role": "system", "content": SYSTEM + "\n" + GUIDES[kind]},
        {"role": "user", "content": user},
    ]
