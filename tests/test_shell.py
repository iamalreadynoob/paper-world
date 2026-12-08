"""A scripted shell session through the full workflow, with a fake model and a fake arXiv."""

from conftest import (
    FakeLLM,
    actions_answer,
    evaluation_answer,
    idea_answer,
    make_pdf,
    queries_answer,
    summary_answer,
)
from paperworld.shell import Shell
from paperworld.sources import arxiv

CANDIDATES = [
    {
        "arxiv_id": "2401.12345",
        "title": "Judging RAG",
        "authors": ["Ada Lovelace"],
        "year": 2024,
        "abstract": "We judge.",
        "source_url": "https://arxiv.org/abs/2401.12345",
        "pdf_url": "https://arxiv.org/pdf/2401.12345",
    },
    {
        "arxiv_id": "2402.00001",
        "title": "Other",
        "authors": [],
        "year": 2024,
        "abstract": "",
        "source_url": "https://arxiv.org/abs/2402.00001",
        "pdf_url": "https://arxiv.org/pdf/2402.00001",
    },
]


def run_session(global_store, lines, llm):
    output: list[str] = []
    feed = iter(lines)

    def read_line(prompt: str) -> str:
        try:
            line = next(feed)
        except StopIteration:
            raise EOFError from None
        output.append(prompt + line)
        return line

    shell = Shell(
        global_store,
        read_line=read_line,
        write=output.append,
        llm_factory=lambda settings, store: llm,
    )
    shell.run()
    return shell, "\n".join(output)


def test_full_workflow(global_store, tmp_path, monkeypatch):
    searched = []

    def fake_search(q, n):
        searched.append((q, n))
        return CANDIDATES[:n]

    monkeypatch.setattr(arxiv, "search", fake_search)
    monkeypatch.setattr(arxiv, "download", lambda aid, dest: make_pdf(dest))
    pid = "arxiv-2401.12345"
    llm = FakeLLM()
    llm.queue("idea", idea_answer())
    llm.queue("query", queries_answer())
    llm.queue("extract", summary_answer())
    llm.queue("evaluate", evaluation_answer())
    llm.queue("actionable", actions_answer(pid))
    llm.queue(
        "skill",
        {
            "name": "ignored",
            "description": "Evaluate RAG answers cheaply.",
            "body": "# RAG guide\n\nSee references/ACTIONS.md.",
        },
    )
    # /query clear: the first answer repeats the old queries and must be rejected.
    llm.queue("query", queries_answer(), queries_answer("fresh"))
    edited = idea_answer()
    edited["constraints"] = ["Runs on one GPU", "Uses open models"]
    llm.queue("idea", edited)

    lines = [
        "/list",
        "demo2",
        "y",
        "/idea I want cheap rag evaluation",
        "/query",
        "/search Q1 --max 2",
        "/download 1",
        "/extract all",
        "/evaluate all",
        "/papers",
        "/actionable",
        "/skill rag-guide",
        "/query clear",
        "/idea edit add the constraint: uses open models",
        "/papers",
        "/idea something else",
        "/exit",
        "/list",
        "/exit",
    ]
    shell, out = run_session(global_store, lines, llm)
    root = tmp_path / "projects" / "demo2"

    assert "No projects yet" in out
    assert "Opened project demo2" in out
    assert searched[0] == ('(abs:"rag eval 1" AND cat:cs.CL)', 2)
    for name in ("IDEA.md", "QUERIES.md", "ACTIONS.md"):
        assert (root / name).is_file()
    assert (root / "papers" / pid / "SUMMARY.md").is_file()
    assert (root / "papers" / pid / "EVALUATION.md").is_file()
    assert "adopt (8/10)" in out

    skill = root / "skills" / "rag-guide"
    assert (skill / "SKILL.md").read_text().startswith("---\nname: rag-guide\n")
    assert (skill / "references" / f"{pid}.md").is_file()

    queries_text = (root / "QUERIES.md").read_text()
    assert "fresh angle 1" in queries_text and "rag eval angle 1" not in queries_text
    clear_calls = [c for c in llm.calls if c["task"] == "query"][1:]
    assert "do not repeat it" in clear_calls[0]["messages"][1]["content"]
    assert "repeats a query of the earlier version" in clear_calls[1]["messages"][-1]["content"]

    edit_call = [c for c in llm.calls if c["task"] == "idea"][1]
    assert (
        "Change request:\nadd the constraint: uses open models"
        in edit_call["messages"][1]["content"]
    )
    assert "Uses open models" in (root / "IDEA.md").read_text()

    papers_tables = [part for part in out.split("Opened project")[1].split("\n") if pid in part]
    assert any("adopt" in row for row in papers_tables)
    assert any("stale" in row for row in papers_tables)
    assert "IDEA.md exists" in out
    assert "Back at the project selection." in out
    assert "1. demo2" in out
    assert not shell.running


def test_unknown_command_and_plain_text_in_project(global_store):
    llm = FakeLLM()
    _, out = run_session(global_store, ["p1", "y", "hello", "/nope", "/exit", "/exit"], llm)
    assert "Commands start with '/'" in out
    assert "Unknown command /nope" in out


def test_settings_commands(global_store):
    llm = FakeLLM()
    lines = [
        "/set model.default m1",
        "/set api_key sk-x",
        "p1",
        "y",
        "/set model.extract m2",
        "/set base_url http://x --global",
        "/config",
        "/exit",
        "/exit",
    ]
    _, out = run_session(global_store, lines, llm)
    assert "model.default = m1 (global)" in out
    assert "does not store API keys" in out
    assert "model.extract = m2 (project)" in out
    assert "base_url = http://x (global)" in out
    assert "PAPERWORLD_API_KEY is set" in out


def test_decline_project_creation(global_store, tmp_path):
    _, out = run_session(global_store, ["newone", "n", "/list", "/exit"], FakeLLM())
    assert "No projects yet" in out
    assert not (tmp_path / "projects" / "newone").exists()


def test_clear_screen_at_both_levels(global_store):
    cleared = []
    lines = ["/clear", "p1", "y", "/clear", "/help", "/exit", "/exit"]
    answers = iter(lines)
    out: list[str] = []
    shell = Shell(
        global_store,
        read_line=lambda prompt: next(answers),
        write=out.append,
        llm_factory=lambda settings, store: FakeLLM(),
        clear_screen=lambda: cleared.append(True),
    )
    shell.run()
    assert len(cleared) == 2
    assert shell.project is None
    assert "/clear" in "\n".join(out)


def test_open_project_folder(global_store, tmp_path, monkeypatch):
    from paperworld.commands import folder

    opened: list = []
    monkeypatch.setattr(folder, "open_folder", opened.append)
    lines = ["/open", "p1", "y", "/open", "/open now", "/help", "/exit", "/exit"]
    _, out = run_session(global_store, lines, FakeLLM())
    assert opened == [tmp_path / "projects" / "p1"]
    assert f"Opened folder {tmp_path / 'projects' / 'p1'}" in out
    assert "Unknown command /open" in out
    assert "/open takes no arguments." in out
    assert "/open                 open the project folder" in out


def test_banner_at_start(global_store):
    _, out = run_session(global_store, ["/exit"], FakeLLM())
    assert out.index("Version") < out.index("paperworld: type a project name")

    lines: list[str] = []
    Shell(global_store, read_line=lambda p: "/exit", write=lines.append, banner="").run()
    assert "Version" not in "\n".join(lines)


def test_empty_lines_between_commands_and_output(global_store):
    feed = iter(["/list", "", "/clear", "/exit"])
    out: list[str] = []

    def read_line(prompt: str) -> str:
        line = next(feed)
        out.append(prompt + line)
        return line

    Shell(
        global_store,
        read_line=read_line,
        write=out.append,
        llm_factory=lambda settings, store: FakeLLM(),
        clear_screen=lambda: None,
        banner="HEADER",
    ).run()
    assert out == [
        "HEADER",
        "",
        "paperworld: type a project name to open or create it, /list, or /help.",
        "",
        "paperworld> /list",
        "",
        "No projects yet. Type a name to create a project.",
        "",
        "paperworld> ",
        "paperworld> /clear",
        "paperworld> /exit",
    ]
