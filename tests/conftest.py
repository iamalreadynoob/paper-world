"""Shared fixtures: an isolated config folder, a fake model client and sample data."""

from __future__ import annotations

import copy
from pathlib import Path

import pytest

from paperworld.projects import create_project
from paperworld.store import Store


class FakeLLM:
    """A model client that returns scripted answers by task, and records the calls."""

    def __init__(self, answers: dict[str, list[dict]] | None = None) -> None:
        self.answers = {task: list(items) for task, items in (answers or {}).items()}
        self.calls: list[dict] = []

    def queue(self, task: str, *answers: dict) -> None:
        self.answers.setdefault(task, []).extend(copy.deepcopy(list(answers)))

    def complete_json(self, task, messages, schema_name, schema):
        self.calls.append(
            {"task": task, "messages": copy.deepcopy(messages), "schema_name": schema_name}
        )
        if not self.answers.get(task):
            raise AssertionError(f"no scripted answer for task {task!r}")
        return copy.deepcopy(self.answers[task].pop(0))


@pytest.fixture(autouse=True)
def isolated_env(tmp_path, monkeypatch):
    monkeypatch.setenv("PAPERWORLD_CONFIG_DIR", str(tmp_path / "config"))
    monkeypatch.setenv("PAPERWORLD_PROJECTS_DIR", str(tmp_path / "projects"))
    monkeypatch.setenv("PAPERWORLD_API_KEY", "test-key")
    monkeypatch.setenv("PAPERWORLD_MODEL", "test-model")
    monkeypatch.delenv("PAPERWORLD_BASE_URL", raising=False)


@pytest.fixture
def global_store(tmp_path):
    store = Store(tmp_path / "config" / "settings.db")
    yield store
    store.close()


@pytest.fixture
def project(tmp_path):
    proj = create_project(tmp_path / "projects", "demo")
    yield proj
    proj.close()


def make_pdf(path: Path, text: str = "A paper about retrieval evaluation.") -> Path:
    import pymupdf

    path.parent.mkdir(parents=True, exist_ok=True)
    doc = pymupdf.open()
    page = doc.new_page()
    page.insert_text((72, 72), text)
    doc.save(path)
    doc.close()
    return path


def idea_answer(title: str = "Cheap RAG evaluation") -> dict:
    return {
        "title": title,
        "problem": "Human labels for RAG answers are slow and costly.",
        "goal": "Score RAG answers automatically with high agreement to humans.",
        "in_scope": ["Answer faithfulness", "Retrieval relevance"],
        "out_of_scope": ["Training new retrievers"],
        "constraints": ["Runs on one GPU"],
        "key_concepts": [{"term": "RAG", "definition": "Retrieval-augmented generation."}],
        "open_questions": ["Which judge model is enough?"],
        "criteria": [
            {"id": "C1", "name": "Label-free", "description": "Needs no human labels."},
            {"id": "C2", "name": "Agreement", "description": "Reports agreement with humans."},
            {"id": "C3", "name": "Cost", "description": "Reports compute cost."},
        ],
    }


def queries_answer(prefix: str = "rag eval", title: str = "Cheap RAG evaluation") -> dict:
    return {
        "title": title,
        "queries": [
            {
                "id": f"Q{n}",
                "text": f"{prefix} angle {n}",
                "arxiv_query": f'abs:"{prefix} {n}" AND cat:cs.CL',
                "criteria": ["C1"],
            }
            for n in range(1, 11)
        ],
    }


def summary_answer(title: str = "Judging RAG") -> dict:
    return {
        "title": title,
        "tldr": "The paper scores RAG answers with an LLM judge. It needs no labels.",
        "problem": "RAG evaluation needs labels.",
        "method": "An LLM judge rates faithfulness and relevance.",
        "key_results": [{"claim": "Agreement with humans", "value": "0.82 Spearman"}],
        "limitations": ["Tested only in English"],
        "techniques": [
            {"name": "Claim split", "how": "Split the answer into claims", "when": "Long answers"}
        ],
    }


def evaluation_answer(verdict: str = "adopt", score: int = 8) -> dict:
    return {
        "verdict": verdict,
        "score": score,
        "verdict_text": "Fits the idea well.",
        "criteria": [
            {"id": "C1", "fit": 2, "reason": "No labels."},
            {"id": "C2", "fit": 2, "reason": "Reports Spearman."},
            {"id": "C3", "fit": 1, "reason": "Cost partly reported."},
        ],
        "strengths": ["Simple"],
        "risks": ["English only"],
        "take": ["Use claim splitting"],
    }


def actions_answer(source: str) -> dict:
    return {
        "synthesis": [{"text": "LLM judges agree with humans", "sources": [source]}],
        "actions": [
            {
                "id": "A1",
                "title": "Build a claim-level judge",
                "priority": "high",
                "effort": "M",
                "criteria": ["C1", "C2"],
                "sources": [source],
                "why": "No labels needed.",
                "how": "Split answers into claims and judge each.",
                "comment": "Start here.",
            }
        ],
        "conflicts": [],
        "not_used": [],
    }
