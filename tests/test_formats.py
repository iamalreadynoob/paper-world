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


def full_documents():
    return [
        (idea, idea_answer()),
        (queries, queries_answer()),
        (summary, summary.merge(summary_answer(), PAPER)),
        (evaluation, evaluation.merge(evaluation_answer(), PAPER["id"], "Judging RAG")),
        (actions, actions.merge(actions_answer(PAPER["id"]), "Cheap RAG evaluation")),
    ]


@pytest.mark.parametrize("module,data", full_documents(), ids=lambda v: getattr(v, "FILE_NAME", ""))
def test_round_trip(module, data):
    assert module.check(data) == []
    text = module.render(data)
    assert module.parse(text) == data
    assert module.render(module.parse(text)) == text


def test_empty_lists_render_as_none_item():
    data = actions.merge(actions_answer(PAPER["id"]), "T")
    text = actions.render(data)
    assert "## Conflicts\n\n- None." in text
    assert actions.parse(text)["conflicts"] == []


def test_idea_rejects_wrong_section_order():
    text = idea.render(idea_answer()).replace("## Goal", "## Goals")
    with pytest.raises(FormatError) as error:
        idea.parse(text)
    assert "sections must be" in str(error.value)


def test_idea_rejects_too_few_criteria():
    data = idea_answer()
    data["criteria"] = data["criteria"][:2]
    assert any("at least 3" in e for e in idea.check(data))


def test_queries_need_exactly_ten_and_no_repeats():
    data = queries_answer()
    data["queries"] = data["queries"][:9]
    assert any("at least 10" in e for e in queries.check(data))
    data = queries_answer()
    data["queries"][1]["text"] = data["queries"][0]["text"].upper()
    assert any("repeats an earlier query" in e for e in queries.check(data))


def test_queries_avoid_list_and_criteria():
    data = queries_answer()
    errors = queries.check(data, criteria_ids=["C2"], avoid=["RAG EVAL ANGLE 3"])
    assert any("unknown criterion C1" in e for e in errors)
    assert any("Q3: repeats a query of the earlier version" in e for e in errors)


def test_summary_tldr_limit_and_title_mismatch():
    data = summary.merge(summary_answer(), PAPER)
    data["tldr"] = "One. Two. Three. Four."
    assert any("sentences" in e for e in summary.check(data))
    text = summary.render(summary.merge(summary_answer(), PAPER)).replace(
        "# Judging RAG", "# Other"
    )
    with pytest.raises(FormatError):
        summary.parse(text)


def test_evaluation_criteria_must_follow_idea():
    data = evaluation.merge(evaluation_answer(), PAPER["id"], "T")
    assert evaluation.check(data, ["C1", "C2", "C3"]) == []
    assert evaluation.check(data, ["C1", "C2"]) != []
    data["verdict"] = "great"
    assert any("one of adopt" in e for e in evaluation.check(data))


def test_actions_sources_must_be_allowed():
    data = actions.merge(actions_answer(PAPER["id"]), "T")
    assert actions.check(data, ["C1", "C2"], [PAPER["id"]], [PAPER["id"]]) == []
    errors = actions.check(data, ["C1"], ["arxiv-other"], [])
    assert any("unknown criterion C2" in e for e in errors)
    assert any("not a paper with the verdict" in e for e in errors)


def test_hand_edit_with_bad_bullet_is_reported():
    text = idea.render(idea_answer()).replace("- Runs on one GPU", "Runs on one GPU")
    with pytest.raises(FormatError) as error:
        idea.parse(text)
    assert "must start with '- '" in str(error.value)
