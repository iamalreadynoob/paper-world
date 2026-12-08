"""Tests for settings, the model retry loop and the arXiv helpers."""

import pytest

from conftest import FakeLLM
from paperworld.config import Settings
from paperworld.errors import FormatError, UsageError
from paperworld.llm import generate, parse_json_reply
from paperworld.sources import arxiv, resolve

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
