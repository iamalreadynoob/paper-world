"""Tests for settings, the model retry loop and the arXiv helpers."""

import re

import pytest

from conftest import (
    FakeLLM,
    actions_answer,
    evaluation_answer,
    idea_answer,
    queries_answer,
    summary_answer,
)
from paperworld.commands.actionable import actions_card
from paperworld.commands.evaluate import evaluation_card
from paperworld.commands.extract import summary_card
from paperworld.commands.idea import idea_card
from paperworld.commands.query import queries_card
from paperworld.config import Settings
from paperworld.errors import FormatError, UsageError
from paperworld.llm import generate, parse_json_reply
from paperworld.sources import arxiv, resolve
from paperworld.store import Store
from paperworld.textui import format_card

ATOM = """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
  <entry>
    <id>http://arxiv.org/abs/2401.12345v2</id>
    <published>2024-01-22T10:00:00Z</published>
    <title>Judging   RAG
      Answers</title>
    <summary> We judge answers. </summary>
    <author><name>Ada Lovelace</name></author>
    <author><name>Alan Turing</name></author>
    <link title="pdf" href="https://arxiv.org/pdf/2401.12345v2" rel="related"/>
  </entry>
  <entry>
    <id>http://arxiv.org/abs/2401.12345v1</id>
    <title>Duplicate</title>
  </entry>
</feed>"""


def test_settings_precedence(global_store, project, monkeypatch):
    settings = Settings(global_store, project.store)
    assert settings.resolve("model.default") == ("test-model", "env")
    assert settings.resolve("model.extract") == ("test-model", "model.default")
    settings.set("model.default", "global-model", "global")
    assert settings.resolve("model.default") == ("global-model", "global")
    settings.set("model.default", "project-model", "project")
    assert settings.resolve("model.default") == ("project-model", "project")
    settings.set("model.extract", "cheap", "project")
    assert settings.model_for("extract") == "cheap"
    settings.unset("model.default", "project")
    assert settings.get("model.default") == "global-model"
    assert settings.resolve("base_url") == ("https://api.openai.com/v1", "default")


def test_settings_refuse_api_key_and_bad_values(global_store):
    settings = Settings(global_store)
    with pytest.raises(UsageError, match="does not store API keys"):
        settings.set("api_key", "sk-1", "global")
    with pytest.raises(UsageError, match="whole number"):
        settings.set("search.max_results", "many", "global")
    with pytest.raises(UsageError, match="no project is open"):
        settings.set("base_url", "http://x", "project")
    with pytest.raises(UsageError, match="unknown setting"):
        settings.set("colour", "red", "global")


def test_api_key_comes_from_the_named_variable(global_store, monkeypatch):
    settings = Settings(global_store)
    assert settings.api_key() == "test-key"
    monkeypatch.setenv("OTHER_KEY", "other")
    settings.set("api_key_env", "OTHER_KEY", "global")
    assert settings.api_key() == "other"


def test_generate_sends_errors_back_and_retries():
    llm = FakeLLM({"idea": [{"x": 1}, {"x": 2}]})
    result = generate(
        llm,
        "idea",
        [{"role": "system", "content": "s"}],
        "IDEA.md",
        {},
        lambda d: [] if d["x"] == 2 else ["x must be 2"],
    )
    assert result == {"x": 2}
    assert "x must be 2" in llm.calls[1]["messages"][-1]["content"]


def test_generate_gives_up_after_three_answers():
    llm = FakeLLM({"idea": [{"x": 1}] * 3})
    with pytest.raises(FormatError):
        generate(
            llm,
            "idea",
            [{"role": "system", "content": "s"}],
            "IDEA.md",
            {},
            lambda d: ["always wrong"],
        )
    assert len(llm.calls) == 3


def test_parse_json_reply_rejects_non_objects():
    with pytest.raises(ValueError):
        parse_json_reply("[1, 2]")


def test_parse_feed_reads_entries_and_removes_duplicates():
    results = arxiv.parse_feed(ATOM)
    assert len(results) == 1
    item = results[0]
    assert item["arxiv_id"] == "2401.12345"
    assert item["title"] == "Judging RAG Answers"
    assert item["authors"] == ["Ada Lovelace", "Alan Turing"]
    assert item["year"] == 2024
    assert item["source_url"] == "https://arxiv.org/abs/2401.12345"


def test_build_query_keeps_arxiv_syntax():
    assert (
        arxiv.build_query('abs:"rag" OR ti:judge', "cs.CL")
        == '(abs:"rag" OR ti:judge) AND cat:cs.CL'
    )


@pytest.mark.parametrize(
    "ref,kind",
    [
        ("2401.12345", "arxiv"),
        ("arXiv:2401.12345v3", "arxiv"),
        ("https://arxiv.org/abs/2401.12345", "arxiv"),
        ("hep-th/9901001", "arxiv"),
        ("10.1145/3292500.3330701", "doi"),
        ("https://doi.org/10.1145/3292500.3330701", "doi"),
        ("https://example.org/paper", "url"),
    ],
)
def test_detect_kind(ref, kind):
    assert resolve.detect_kind(ref) == kind


def test_detect_kind_unknown():
    with pytest.raises(UsageError, match="--kind"):
        resolve.detect_kind("just words")


def test_add_local_pdf_and_attach(project, tmp_path, monkeypatch):
    from conftest import make_pdf

    paper = resolve.add_reference(project, str(make_pdf(tmp_path / "My Paper.pdf")))
    assert paper["id"] == "pdf-my-paper" and paper["status"] == "ready"
    monkeypatch.setattr(resolve, "download_pdf", lambda url, dest: False)
    doi_paper = resolve.add_reference(project, "10.1000/xyz-1")
    assert doi_paper["status"] == "needs-pdf"
    attached = resolve.attach_pdf(project, doi_paper["id"], make_pdf(tmp_path / "x.pdf"))
    assert attached["status"] == "ready"
    with pytest.raises(UsageError, match="already"):
        resolve.add_reference(project, "10.1000/xyz-1")


def test_store_counts_tokens_after_a_call(tmp_path):
    store = Store(tmp_path / "s.db")
    assert store.last_llm_call() == 0
    assert store.llm_tokens_since(0) == 0
    store.log_llm_call("idea", "m", 10, 5)
    first = store.last_llm_call()
    store.log_llm_call("idea", "m", 100, 20)
    store.log_llm_call("query", "m", 1, 1)
    assert store.llm_tokens_since(first) == 122
    assert store.llm_tokens_since(0) == 137
    store.close()


def test_card_lines_have_the_same_width():
    sections = [
        ("Problem", [("", "word " * 40)]),
        ("Criteria", [("C1  ", "a long criterion text " * 5), ("C2  ", "short")]),
    ]
    plain = format_card(["Title", "meta line"], sections, "Footer text.", 50, color=False)
    lines = plain.split("\n")
    assert all(len(line) == 50 for line in lines)
    assert lines[0].startswith("╭") and lines[-1].startswith("╰")
    assert "│ PROBLEM" in plain and "│ C1  a long" in plain and "│     criterion" in plain
    colored = format_card(["Title", "meta line"], sections, "Footer text.", 50, color=True)
    assert re.sub(r"\x1b\[[0-9;]*m", "", colored) == plain
    assert "\x1b[1;38;2;224;195;255mPROBLEM" in colored


def test_idea_card_footer_counts_open_questions():
    data = idea_answer()
    data["metadata"] = {
        "format_version": 1,
        "models": ["m"],
        "tokens": 1234,
        "created": "2026-12-08 14:02 UTC",
        "updated": "2026-12-08 14:02 UTC",
    }
    card = idea_card(data, 60, color=False)
    assert "Format v1 · m · 1,234 tokens" in card
    assert "You have 1 open question. View it with /idea questions." in card
    assert "Which judge model" not in card
    data["open_questions"] = []
    assert "No open questions." in idea_card(data, 60, color=False)


def test_actions_card_lists_the_action_space():
    data = actions_answer("arxiv-1")
    second = dict(data["actions"][0], id="A2", title="Add a cost report", priority="low")
    data["actions"].append(second)
    data["metadata"] = {
        "format_version": 1,
        "models": ["m"],
        "tokens": 99,
        "created": "2026-12-08 14:02 UTC",
        "updated": "2026-12-08 14:02 UTC",
    }
    card = actions_card(data, 70, color=False)
    lines = card.split("\n")
    assert all(len(line) == 70 for line in lines)
    assert "│ Actions " in card and "Format v1 · m · 99 tokens" in card
    assert "│ ACTION SPACE" in card
    assert "│ A1  Build a claim-level judge" in card
    assert "│     Priority high · Effort M · Criteria C1, C2" in card
    assert "│     Sources: arxiv-1" in card
    assert "│     How: Split answers into claims and judge each." in card
    assert "│ CONFLICTS" in card and "│ None." in card
    assert "2 actions: 1 high, 0 medium, 1 low priority." in card


def test_queries_card_lists_all_queries():
    data = queries_answer()
    data["queries"][1]["criteria"] = []
    data["dates"] = {q["id"]: "2026-12-08" for q in data["queries"]}
    data["metadata"] = {
        "format_version": 1,
        "models": ["m"],
        "tokens": 1234,
        "created": "2026-12-08 14:02 UTC",
        "updated": "2026-12-08 14:02 UTC",
    }
    card = queries_card(data, 70, color=False)
    lines = card.split("\n")
    assert all(len(line) == 70 for line in lines)
    assert "│ Queries " in card and "Format v1 · m · 1,234 tokens" in card
    assert "│ QUERIES TABLE" in card
    assert "│ Q1  rag eval angle 1" in card and "│ Q10 rag eval angle 10" in card
    assert '│     arXiv: abs:"rag eval 1" AND cat:cs.CL' in card
    assert "│     Criteria C1 · Added 2026-12-08" in card
    assert "│     Criteria - · Added 2026-12-08" in card
    assert "10 queries. Run one with /search Q1." in card
    data["queries"] = data["queries"][:1]
    assert "1 query. Run one with /search Q1." in queries_card(data, 70, color=False)


def test_summary_card():
    data = summary_answer()
    data.update(paper_id="arxiv-1", authors=["Ada", "Alan"], year=2024, source="https://x/1")
    data["metadata"] = {
        "format_version": 1,
        "models": ["m"],
        "tokens": 2500,
        "created": "2026-12-08 14:02 UTC",
        "updated": "2026-12-08 14:02 UTC",
    }
    card = summary_card(data, 70, color=False)
    assert all(len(line) == 70 for line in card.split("\n"))
    assert "│ Ada, Alan · 2024" in card
    assert "│ arxiv-1 · Format v1 · m · 2,500 tokens" in card
    assert "│ TL;DR" in card and "│ REUSABLE TECHNIQUES" in card
    assert "│   When to use: " in card
    assert "│ Source: https://x/1" in card
    data.update(authors=[], year=None, source="")
    card = summary_card(data, 70, color=False)
    assert "│ Unknown authors · unknown year" in card
    assert "Source:" not in card


def test_evaluation_card():
    data = evaluation_answer()
    data.update(paper_id="arxiv-1", title="Judging RAG")
    data["metadata"] = {
        "format_version": 1,
        "models": ["m"],
        "tokens": 1500,
        "created": "2026-12-08 14:02 UTC",
        "updated": "2026-12-08 14:02 UTC",
    }
    card = evaluation_card(data, 70, color=False)
    assert all(len(line) == 70 for line in card.split("\n"))
    assert "│ Evaluation: Judging RAG" in card
    assert "│ Verdict adopt · Score 8/10" in card
    assert "│ arxiv-1 · Format v1 · m · 1,500 tokens" in card
    assert "│ C1  Fit 2/2: No labels." in card
    assert "│ STRENGTHS FOR THIS IDEA" in card and "│ WHAT TO TAKE" in card
    assert "│ Criteria fit: 5/6." in card


def test_score_threshold_settings(global_store, project):
    settings = Settings(global_store, project.store)
    assert settings.get_score("actionable.min_score") is None
    assert settings.resolve("skill.min_score") == (None, "actionable.min_score")
    settings.set("actionable.min_score", "7", "global")
    assert settings.get_score("actionable.min_score") == 7
    assert settings.resolve("skill.min_score") == ("7", "actionable.min_score")
    settings.set("skill.min_score", "0", "project")
    assert settings.get_score("skill.min_score") == 0
    for value in ("11", "-1", "high", "7.5", "²"):
        with pytest.raises(UsageError, match="from 0 to 10"):
            settings.set("actionable.min_score", value, "global")
    keys = [row[0] for row in settings.rows()]
    assert "actionable.min_score" in keys and "skill.min_score" in keys
