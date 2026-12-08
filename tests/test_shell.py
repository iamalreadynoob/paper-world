"""A scripted shell session through the full workflow, with a fake model and a fake arXiv."""

import copy

from conftest import (
    FakeLLM,
    actions_answer,
    evaluation_answer,
    idea_answer,
    make_pdf,
    queries_answer,
    summary_answer,
)
from paperworld.formats import idea as idea_format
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


def run_session(global_store, lines, llm, factory=None):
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
        llm_factory=factory or (lambda settings, store: llm),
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
        "/query create",
        "/query show",
        "/search Q1 --max 2",
        "/download 1",
        "/extract all",
        "/extract 1 show",
        "/extract all show now",
        "/evaluate all",
        "/evaluate 1 show",
        "/papers",
        "/actionable",
        "/actionable show",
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
    assert "│ ACTION SPACE" in out
    assert "│ REUSABLE TECHNIQUES" in out
    assert "│ Verdict adopt · Score 8/10" in out
    evaluation_text = (root / "papers" / pid / "EVALUATION.md").read_text()
    assert "\n# Evaluation: Judging RAG\n\n## Metadata\n" in evaluation_text
    assert "'show' takes no other words." in out
    summary_text = (root / "papers" / pid / "SUMMARY.md").read_text()
    assert "\n# Judging RAG\n\n## Metadata\n" in summary_text
    assert "1 action: 1 high, 0 medium, 0 low priority." in out
    assert "│ QUERIES TABLE" in out
    assert "10 queries. Run one with /search Q1." in out
    assert (root / "ACTIONS.md").read_text().startswith("# Actions\n\n## Metadata\n")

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


def test_idea_show_questions_and_answer(global_store, tmp_path):
    llm = FakeLLM()
    first = idea_answer()
    first["open_questions"] = ["Which judge model is enough?", "Is latency important?"]
    answered = copy.deepcopy(first)
    answered["constraints"].append("The judge model is Llama 3 8B")
    answered["open_questions"] = ["Is latency important?"]
    llm.queue("idea", first, first, answered)

    def factory(settings, store):
        class Client:
            def complete_json(self, task, messages, schema_name, schema):
                store.log_llm_call(task, settings.model_for(task), 100, 20)
                return llm.complete_json(task, messages, schema_name, schema)

        return Client()

    lines = [
        "p1",
        "y",
        "/idea show",
        "/idea cheap rag evaluation",
        "/idea show",
        "/idea questions",
        "/idea answer 3 no",
        "/idea answer 1 Llama 3 8B is enough",
        "/idea questions",
        "/exit",
        "/exit",
    ]
    _, out = run_session(global_store, lines, llm, factory)

    assert "IDEA.md does not exist yet" in out
    card = out[out.index("╭") : out.index("╯")]
    assert "Cheap RAG evaluation" in card and "Llama" not in card
    assert "You have 2 open questions. View them with /idea questions." in card
    assert "Which judge model" not in card
    assert "1. Which judge model is enough?\n2. Is latency important?" in out
    assert "There is no open question 3. See /idea questions." in out
    assert "Answered question 1. Open questions left: 1." in out
    assert out.rstrip().split("Answered question 1.")[1].count("1. Is latency important?") == 1

    answer_calls = [c for c in llm.calls if c["task"] == "idea"][1:]
    assert (
        'The user answers the open question "Which judge model is enough?" with: '
        "Llama 3 8B is enough" in answer_calls[0]["messages"][1]["content"]
    )
    assert "still has the answered question" in answer_calls[1]["messages"][-1]["content"]

    data = idea_format.parse((tmp_path / "projects" / "p1" / "IDEA.md").read_text())
    assert data["open_questions"] == ["Is latency important?"]
    assert "The judge model is Llama 3 8B" in data["constraints"]
    meta = data["metadata"]
    assert meta["models"] == ["test-model"]
    assert meta["tokens"] == 3 * 120
    assert meta["created"] <= meta["updated"]


def test_idea_subcommands_take_no_extra_words(global_store):
    llm = FakeLLM()
    llm.queue("idea", idea_answer())
    lines = [
        "p1",
        "y",
        "/actionable show",
        "/idea x",
        "/idea show now",
        "/idea questions all",
        "/idea answer one",
        "/exit",
        "/exit",
    ]
    _, out = run_session(global_store, lines, llm)
    assert "'show' takes no other words." in out
    assert "'questions' takes no other words." in out
    assert "Use /idea answer <n> <answer>." in out
    assert "ACTIONS.md does not exist yet. Make it with /actionable." in out


def test_query_appends_new_sets_with_dates(global_store, tmp_path):
    from paperworld.formats import queries as queries_format

    llm = FakeLLM()
    llm.queue("idea", idea_answer())
    repeated = queries_answer("more", first=11)
    repeated["queries"][0]["arxiv_query"] = queries_answer()["queries"][0]["arxiv_query"]
    llm.queue("query", queries_answer(), repeated, queries_answer("more", first=11))
    lines = [
        "p1",
        "y",
        "/idea cheap rag",
        "/query create",
        '/query create "more angles"',
        "/exit",
        "/exit",
    ]
    _, out = run_session(global_store, lines, llm)

    path = tmp_path / "projects" / "p1" / "QUERIES.md"
    data = queries_format.parse(path.read_text())
    assert [q["id"] for q in data["queries"]] == [f"Q{n}" for n in range(1, 21)]
    assert data["queries"][0]["text"] == "rag eval angle 1"
    assert data["queries"][10]["text"] == "more angle 11"
    assert len(set(data["dates"].values())) == 1
    assert data["metadata"]["models"] == ["test-model"]
    assert "Added Q11 to Q20 to QUERIES.md:" in out
    assert "Run one with /search Q11." in out
    assert "Q1  rag eval angle 1" not in out.split("Added Q11")[1]

    append_calls = [c for c in llm.calls if c["task"] == "query"][1:]
    user = append_calls[0]["messages"][1]["content"]
    assert "Write 10 new queries, with the ids Q11 to Q20." in user
    assert "do not repeat its items" in user
    assert "User request:\nmore angles" in user
    assert "Q11: the arXiv query repeats" in append_calls[1]["messages"][-1]["content"]

    # A hand-set old date survives an edit; the edited query keeps its id and date.
    old_cell = "| C1 | " + data["dates"]["Q1"] + " |"
    path.write_text(path.read_text().replace(old_cell, "| C1 | 2026-01-01 |", 1))
    edited = {"queries": copy.deepcopy(data["queries"])}
    edited["queries"][2]["text"] = "rag eval angle 3, narrower"
    llm.queue("query", edited)
    _, out = run_session(global_store, ["p1", "/query edit narrow Q3", "/exit", "/exit"], llm)
    after = queries_format.parse(path.read_text())
    assert after["dates"]["Q1"] == "2026-01-01"
    assert after["queries"][2]["text"] == "rag eval angle 3, narrower"
    assert len(after["queries"]) == 20
    assert after["metadata"]["created"] == data["metadata"]["created"]


def test_query_subcommands_and_text_without_idea(global_store, tmp_path):
    llm = FakeLLM()
    answer = queries_answer()
    for query in answer["queries"]:
        query["criteria"] = []
    llm.queue("query", answer)
    lines = [
        "p1",
        "y",
        "/query",
        "/query cheap rag",
        "/query show",
        "/query create",
        '/query create "cheap rag evaluation"',
        "/query show all",
        "/exit",
        "/exit",
    ]
    _, out = run_session(global_store, lines, llm)
    usage = "Use /query create [<text>], /query show, /query edit <request> or /query clear."
    assert out.count(usage) == 2
    assert "QUERIES.md does not exist yet. Make it with /query create." in out
    assert "Write /idea first, or give a text: /query create <what you look for>" in out
    assert "'show' takes no other words." in out
    calls = [c for c in llm.calls if c["task"] == "query"]
    assert len(calls) == 1
    assert "User request:\ncheap rag evaluation" in calls[0]["messages"][1]["content"]
    assert (tmp_path / "projects" / "p1" / "QUERIES.md").is_file()


def test_download_all_candidates(global_store, tmp_path, monkeypatch):
    monkeypatch.setattr(arxiv, "search", lambda q, n: CANDIDATES[:n])
    monkeypatch.setattr(arxiv, "download", lambda aid, dest: make_pdf(dest))
    lines = ["demo", "y", "/download all", "/search judges --max 2", "/download", "/download all"]
    lines += ["/download ALL", "/exit", "/exit"]
    _, out = run_session(global_store, lines, FakeLLM())
    papers = tmp_path / "projects" / "demo" / "papers"
    assert "No search results. Run /search first." in out
    assert "Download with /download 1,3,5 or /download all" in out
    assert "Give candidate numbers or all: /download 1,3,5, /download all" in out
    assert "arxiv-2401.12345: ready  Judging RAG" in out
    assert "arxiv-2402.00001: ready  Other" in out
    assert out.count(": in the project already.") == 2
    assert (papers / "arxiv-2401.12345").is_dir()
    assert (papers / "arxiv-2402.00001").is_dir()


def test_score_threshold_for_actionable_and_skill(global_store, tmp_path, monkeypatch):
    monkeypatch.setattr(arxiv, "search", lambda q, n: CANDIDATES[:n])
    monkeypatch.setattr(arxiv, "download", lambda aid, dest: make_pdf(dest))
    high, low = "arxiv-2401.12345", "arxiv-2402.00001"
    skill = {"name": "x", "description": "Guide.", "body": "# Guide"}
    llm = FakeLLM()
    llm.queue("idea", idea_answer())
    llm.queue("extract", summary_answer(), summary_answer())
    llm.queue("evaluate", evaluation_answer("adopt", 8), evaluation_answer("maybe", 5))
    llm.queue("actionable", actions_answer(low), actions_answer(high))
    llm.queue("skill", skill, skill)
    lines = ["demo", "y", "/idea cheap rag evaluation", "/search judges --max 2", "/download all"]
    lines += ["/extract all", "/evaluate all", "/set actionable.min_score 11"]
    lines += ["/set actionable.min_score 9", "/actionable", "/set actionable.min_score 7"]
    lines += ["/config", "/actionable", "/skill one", "/set skill.min_score 9", "/skill"]
    lines += ["/set skill.min_score 0", "/skill two", "/exit", "/exit"]
    _, out = run_session(global_store, lines, llm)
    root = tmp_path / "projects" / "demo"

    assert "actionable.min_score must be a whole number from 0 to 10" in out
    for key in ("actionable.min_score", "skill.min_score"):
        assert (
            f"No paper with the verdict adopt or maybe has a score of 9 or more. "
            f"Lower {key} or remove it with /unset." in out
        )
    assert "skill.min_score       7" in out and "actionable.min_score" in out
    prompt = [c for c in llm.calls if c["task"] == "actionable"][0]["messages"][1]["content"]
    assert f"- {low}: the score 5 is below the threshold 7" in prompt
    assert f"=== Paper {high} ===" in prompt and f"=== Paper {low} ===" not in prompt
    retry = [c for c in llm.calls if c["task"] == "actionable"][1]["messages"][-1]["content"]
    assert f"A1: {low} is not a source paper" in retry
    assert out.count("1 paper with a score below 7 is not used.") == 2
    assert not (root / "skills" / "one" / "references" / f"{low}.md").exists()
    assert (root / "skills" / "one" / "references" / f"{high}.md").is_file()
    assert (root / "skills" / "two" / "references" / f"{low}.md").is_file()
    assert "1 paper with a score below 0" not in out
