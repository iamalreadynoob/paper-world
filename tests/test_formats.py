"""Round-trip and rejection tests for the five strict documents."""

from typing import Any

import pytest

from conftest import actions_answer, evaluation_answer, idea_answer, queries_answer, summary_answer
from paperworld.errors import FormatError
from paperworld.formats import actions, evaluation, idea, queries, summary

PAPER: dict[str, Any] = {
    "id": "arxiv-2401.12345",
    "title": "Judging RAG",
    "authors": ["A. Author"],
    "year": 2024,
    "source_url": "https://arxiv.org/abs/2401.12345",
    "ref": "2401.12345",
}
IDEA_METADATA: dict[str, Any] = {
    "format_version": 1,
    "models": ["model-a", "model-b"],
    "tokens": 12345,
    "created": "2026-12-08 14:02 UTC",
    "updated": "2026-12-08 15:40 UTC",
}


def idea_document() -> dict:
    return {**idea_answer(), "metadata": dict(IDEA_METADATA)}


def actions_document() -> dict:
    return {**actions_answer(PAPER["id"]), "metadata": dict(IDEA_METADATA)}


def summary_document() -> dict:
    return {**summary.merge(summary_answer(), PAPER), "metadata": dict(IDEA_METADATA)}


def evaluation_document() -> dict:
    data = evaluation.merge(evaluation_answer(), PAPER["id"], "Judging RAG")
    return {**data, "metadata": dict(IDEA_METADATA)}


def queries_document() -> dict:
    data = queries_answer()
    data["dates"] = {q["id"]: "2026-12-08" for q in data["queries"]}
    data["metadata"] = dict(IDEA_METADATA)
    return data


def full_documents():
    return [
        (idea, idea_document()),
        (queries, queries_document()),
        (summary, summary_document()),
        (evaluation, evaluation_document()),
        (actions, actions_document()),
    ]


@pytest.mark.parametrize("module,data", full_documents(), ids=lambda v: getattr(v, "FILE_NAME", ""))
def test_round_trip(module, data):
    assert module.check(data) == []
    text = module.render(data)
    assert module.parse(text) == data
    assert module.render(module.parse(text)) == text


def test_empty_lists_render_as_none_item():
    data = actions_document()
    text = actions.render(data)
    assert "## Conflicts\n\n- None." in text
    assert actions.parse(text)["conflicts"] == []


def test_idea_rejects_wrong_section_order():
    text = idea.render(idea_document()).replace("## Goal", "## Goals")
    with pytest.raises(FormatError) as error:
        idea.parse(text)
    assert "sections must be" in str(error.value)


def test_idea_rejects_too_few_criteria():
    data = idea_answer()
    data["criteria"] = data["criteria"][:2]
    assert any("at least 3" in e for e in idea.check(data))


def test_queries_count_and_no_repeats():
    data = queries_answer()
    data["queries"] = data["queries"][:9]
    assert any("must have 10 queries; found 9" in e for e in queries.check(data, count=10))
    assert queries.check(data) == []
    data = queries_answer()
    data["queries"][1]["text"] = data["queries"][0]["text"].upper()
    assert any("Q2: the query text repeats" in e for e in queries.check(data))
    data = queries_answer()
    data["queries"][4]["arxiv_query"] = data["queries"][0]["arxiv_query"]
    assert any("Q5: the arXiv query repeats" in e for e in queries.check(data))


def test_queries_avoid_list_and_criteria():
    data = queries_answer()
    errors = queries.check(data, criteria_ids=["C2"], avoid=["RAG EVAL ANGLE 3"])
    assert any("unknown criterion C1" in e for e in errors)
    assert any("Q3: repeats a query of the earlier version" in e for e in errors)


def test_summary_tldr_limit_and_title_mismatch():
    data = summary.merge(summary_answer(), PAPER)
    data["tldr"] = "One. Two. Three. Four."
    assert any("sentences" in e for e in summary.check(data))
    text = summary.render(summary_document()).replace("# Judging RAG", "# Other")
    with pytest.raises(FormatError):
        summary.parse(text)


def test_evaluation_criteria_must_follow_idea():
    data = evaluation.merge(evaluation_answer(), PAPER["id"], "T")
    assert evaluation.check(data, ["C1", "C2", "C3"]) == []
    assert evaluation.check(data, ["C1", "C2"]) != []
    data["verdict"] = "great"
    assert any("one of adopt" in e for e in evaluation.check(data))


def test_actions_sources_must_be_allowed():
    data = actions_document()
    assert actions.check(data, ["C1", "C2"], [PAPER["id"]], [PAPER["id"]]) == []
    errors = actions.check(data, ["C1"], ["arxiv-other"], [])
    assert any("unknown criterion C2" in e for e in errors)
    assert any("not a paper with the verdict" in e for e in errors)


def test_hand_edit_with_bad_bullet_is_reported():
    text = idea.render(idea_document()).replace("- Runs on one GPU", "Runs on one GPU")
    with pytest.raises(FormatError) as error:
        idea.parse(text)
    assert "must start with '- '" in str(error.value)


def test_idea_title_and_metadata_after_it():
    text = idea.render(idea_document())
    assert text.startswith(
        "# Cheap RAG evaluation\n\n## Metadata\n\n"
        "- **Format version**: 1\n"
        "- **Models**: model-a, model-b\n"
        "- **Tokens**: 12,345\n"
        "- **Created**: 2026-12-08 14:02 UTC\n"
        "- **Updated**: 2026-12-08 15:40 UTC\n\n## Problem"
    )
    assert "Idea:" not in text


@pytest.mark.parametrize(
    "old,new,message",
    [
        ("**Format version**: 1", "**Format version**: 2", "format version 2 is not supported"),
        ("**Tokens**: 12,345", "**Tokens**: many", "tokens must be a number"),
        ("**Created**: 2026-12-08 14:02 UTC", "**Created**: yesterday", "Created must look like"),
        ("- **Models**: model-a, model-b\n", "", "must have the fields"),
    ],
)
def test_idea_rejects_bad_metadata(old, new, message):
    text = idea.render(idea_document())
    assert old in text
    with pytest.raises(FormatError) as error:
        idea.parse(text.replace(old, new))
    assert message in str(error.value)


def test_idea_rejects_the_old_format():
    text = idea.render(idea_document()).replace("# Cheap", "# Idea: Cheap")
    text = text[: text.index("## Metadata")] + text[text.index("## Problem") :]
    with pytest.raises(FormatError) as error:
        idea.parse(text)
    assert "sections must be" in str(error.value)


def test_queries_title_metadata_and_date_column():
    data = queries_document()
    data["queries"] += queries_answer("more", first=11)["queries"]
    data["dates"].update({f"Q{n}": "2026-12-09" for n in range(11, 21)})
    text = queries.render(data)
    assert text.startswith("# Queries\n\n## Metadata\n\n- **Format version**: 1\n")
    assert "\n## Queries Table\n\n| # | Query | arXiv query | Criteria | Date |\n" in text
    assert '| Q20 | more angle 20 | `abs:"more 20" AND cat:cs.CL` | C1 | 2026-12-09 |' in text
    assert queries.parse(text) == data


@pytest.mark.parametrize(
    "old,new,message",
    [
        ("# Queries\n", "# Queries: Cheap RAG\n", "the first line must be '# Queries'"),
        ("| C1 | 2026-12-08 |", "| C1 | today |", "Q1: the date must look like"),
        ("**Format version**: 1", "**Format version**: 0", "format version 0 is not supported"),
    ],
)
def test_queries_reject_bad_title_dates_and_version(old, new, message):
    text = queries.render(queries_document())
    with pytest.raises(FormatError) as error:
        queries.parse(text.replace(old, new, 1))
    assert message in str(error.value)


def test_actions_title_metadata_and_action_space():
    text = actions.render(actions_document())
    assert text.startswith("# Actions\n\n## Metadata\n\n- **Format version**: 1\n")
    assert "\n## Action Space\n\n### A1: " in text
    assert "Actions:" not in text
    with pytest.raises(FormatError) as error:
        actions.parse(text.replace("# Actions\n", "# Actions: Cheap RAG\n", 1))
    assert "the first line must be '# Actions'" in str(error.value)
    with pytest.raises(FormatError) as error:
        actions.parse(text.replace("## Action Space", "## Actions", 1))
    assert "sections must be" in str(error.value)


def test_summary_metadata_after_the_title():
    text = summary.render(summary_document())
    body = text.split("---\n", 2)[2]
    assert body.startswith("\n# Judging RAG\n\n## Metadata\n\n- **Format version**: 1\n")
    assert "\n## TL;DR\n" in body
    with pytest.raises(FormatError) as error:
        summary.parse(text.replace("**Format version**: 1", "**Format version**: 3"))
    assert "format version 3 is not supported" in str(error.value)


def test_evaluation_metadata_after_the_title():
    text = evaluation.render(evaluation_document())
    body = text.split("---\n", 2)[2]
    assert body.startswith(
        "\n# Evaluation: Judging RAG\n\n## Metadata\n\n- **Format version**: 1\n"
    )
    assert "\n## Verdict\n" in body
    with pytest.raises(FormatError) as error:
        evaluation.parse(text.replace("**Format version**: 1", "**Format version**: 2"))
    assert "format version 2 is not supported" in str(error.value)
