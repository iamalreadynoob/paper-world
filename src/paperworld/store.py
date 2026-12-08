"""Keep settings, papers, candidates and file records in a SQLite file.

The global store and each project store use the same tables. A paper is a
dict with the keys ``id``, ``kind``, ``ref``, ``title``, ``authors``,
``year``, ``abstract``, ``source_url``, ``pdf_url``, ``status`` and
``added_at``.
"""

from __future__ import annotations

import json
import sqlite3
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

SCHEMA: str = """
CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS inputs (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS papers (
    id TEXT PRIMARY KEY,
    kind TEXT NOT NULL,
    ref TEXT NOT NULL,
    title TEXT NOT NULL DEFAULT '',
    authors TEXT NOT NULL DEFAULT '[]',
    year INTEGER,
    abstract TEXT NOT NULL DEFAULT '',
    source_url TEXT NOT NULL DEFAULT '',
    pdf_url TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL,
    added_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS candidates (
    position INTEGER PRIMARY KEY,
    arxiv_id TEXT NOT NULL,
    title TEXT NOT NULL,
    authors TEXT NOT NULL,
    year INTEGER,
    abstract TEXT NOT NULL,
    source_url TEXT NOT NULL,
    pdf_url TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS artifacts (
    path TEXT PRIMARY KEY,
    kind TEXT NOT NULL,
    input_hash TEXT NOT NULL,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS llm_calls (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task TEXT NOT NULL,
    model TEXT NOT NULL,
    prompt_tokens INTEGER NOT NULL,
    completion_tokens INTEGER NOT NULL,
    at TEXT NOT NULL
);
"""

PAPER_FIELDS: tuple[str, ...] = (
    "id",
    "kind",
    "ref",
    "title",
    "authors",
    "year",
    "abstract",
    "source_url",
    "pdf_url",
    "status",
    "added_at",
)

CANDIDATE_FIELDS: tuple[str, ...] = (
    "arxiv_id",
    "title",
    "authors",
    "year",
    "abstract",
    "source_url",
    "pdf_url",
)


def _now() -> str:
    return datetime.now(UTC).isoformat(timespec="microseconds")


def _decode(row: sqlite3.Row | None) -> dict[str, Any] | None:
    if row is None:
        return None
    data = dict(row)
    if "authors" in data:
        data["authors"] = json.loads(data["authors"])
    return data


class Store:
    """Read and write the tables of one SQLite file.

    Args:
        path: Path of the SQLite file. The parent folders are made when they
            do not exist.
    """

    def __init__(self, path: Path) -> None:
        self.path = path
        path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(path)
        self.conn.row_factory = sqlite3.Row
        self.conn.executescript(SCHEMA)

    def close(self) -> None:
        """Close the connection."""
        self.conn.close()

    def get_setting(self, key: str) -> str | None:
        """Return the value of a setting, or None.

        Args:
            key: Setting key.
        """
        row = self.conn.execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
        return None if row is None else row["value"]

    def set_setting(self, key: str, value: str) -> None:
        """Write the value of a setting.

        Args:
            key: Setting key.
            value: Setting value.
        """
        with self.conn:
            self.conn.execute(
                "INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", (key, value)
            )

    def delete_setting(self, key: str) -> None:
        """Remove a setting.

        Args:
            key: Setting key.
        """
        with self.conn:
            self.conn.execute("DELETE FROM settings WHERE key = ?", (key,))

    def get_input(self, key: str) -> str | None:
        """Return a saved user input, or None.

        Args:
            key: Input key, for example ``idea.text``.
        """
        row = self.conn.execute("SELECT value FROM inputs WHERE key = ?", (key,)).fetchone()
        return None if row is None else row["value"]

    def set_input(self, key: str, value: str) -> None:
        """Save a user input, for a later ``clear``.

        Args:
            key: Input key.
            value: User input.
        """
        with self.conn:
            self.conn.execute(
                "INSERT OR REPLACE INTO inputs (key, value) VALUES (?, ?)", (key, value)
            )

    def add_paper(self, paper: dict[str, Any]) -> None:
        """Add a paper.

        Args:
            paper: Paper with the keys in ``PAPER_FIELDS``. Missing keys get
                empty values, and ``added_at`` gets the current UTC time.
        """
        row: dict[str, Any] = {
            "title": "",
            "authors": [],
            "year": None,
            "abstract": "",
            "source_url": "",
            "pdf_url": "",
            "added_at": _now(),
        }
        row.update({key: value for key, value in paper.items() if value is not None})
        row["authors"] = json.dumps(row["authors"])
        values = [row.get(field) for field in PAPER_FIELDS]
        with self.conn:
            self.conn.execute(
                f"INSERT INTO papers ({', '.join(PAPER_FIELDS)}) "
                f"VALUES ({', '.join('?' for _ in PAPER_FIELDS)})",
                values,
            )

    def update_paper(self, paper_id: str, **fields: Any) -> None:
        """Change fields of a paper.

        Args:
            paper_id: Id of the paper.
            **fields: New values by column name.

        Raises:
            ValueError: A name is not a paper column.
        """
        unknown = [name for name in fields if name not in PAPER_FIELDS]
        if unknown:
            raise ValueError(f"Unknown paper fields: {unknown}")
        if "authors" in fields:
            fields["authors"] = json.dumps(fields["authors"])
        assignments = ", ".join(f"{name} = ?" for name in fields)
        with self.conn:
            self.conn.execute(
                f"UPDATE papers SET {assignments} WHERE id = ?", [*fields.values(), paper_id]
            )

    def get_paper(self, paper_id: str) -> dict[str, Any] | None:
        """Return a paper, or None.

        Args:
            paper_id: Id of the paper.
        """
        row = self.conn.execute("SELECT * FROM papers WHERE id = ?", (paper_id,)).fetchone()
        return _decode(row)

    def list_papers(self) -> list[dict[str, Any]]:
        """Return all papers in the order that they were added."""
        rows = self.conn.execute("SELECT * FROM papers ORDER BY added_at, rowid").fetchall()
        return [_decode(row) for row in rows]  # type: ignore[misc]

    def replace_candidates(self, candidates: list[dict[str, Any]]) -> None:
        """Replace the search candidates with new ones.

        Args:
            candidates: New candidates in table order.
        """
        with self.conn:
            self.conn.execute("DELETE FROM candidates")
            for position, candidate in enumerate(candidates, start=1):
                values = [candidate.get(field) for field in CANDIDATE_FIELDS]
                values[CANDIDATE_FIELDS.index("authors")] = json.dumps(candidate.get("authors", []))
                self.conn.execute(
                    f"INSERT INTO candidates (position, {', '.join(CANDIDATE_FIELDS)}) "
                    f"VALUES (?, {', '.join('?' for _ in CANDIDATE_FIELDS)})",
                    [position, *values],
                )

    def list_candidates(self) -> list[dict[str, Any]]:
        """Return the search candidates in table order."""
        rows = self.conn.execute("SELECT * FROM candidates ORDER BY position").fetchall()
        return [_decode(row) for row in rows]  # type: ignore[misc]

    def record_artifact(self, path: str, kind: str, input_hash: str) -> None:
        """Record the input hash of a written file.

        Args:
            path: Path of the file, relative to the project folder.
            kind: Document kind.
            input_hash: Hash of the inputs that made the file.
        """
        with self.conn:
            self.conn.execute(
                "INSERT OR REPLACE INTO artifacts (path, kind, input_hash, created_at) "
                "VALUES (?, ?, ?, ?)",
                (path, kind, input_hash, _now()),
            )

    def get_artifact(self, path: str) -> dict[str, Any] | None:
        """Return the record of a written file, or None.

        Args:
            path: Path of the file, relative to the project folder.
        """
        row = self.conn.execute("SELECT * FROM artifacts WHERE path = ?", (path,)).fetchone()
        return None if row is None else dict(row)

    def log_llm_call(
        self, task: str, model: str, prompt_tokens: int, completion_tokens: int
    ) -> None:
        """Record one model request and its token counts.

        Args:
            task: Task of the request.
            model: Model of the request.
            prompt_tokens: Tokens sent.
            completion_tokens: Tokens received.
        """
        with self.conn:
            self.conn.execute(
                "INSERT INTO llm_calls (task, model, prompt_tokens, completion_tokens, at) "
                "VALUES (?, ?, ?, ?, ?)",
                (task, model, prompt_tokens, completion_tokens, _now()),
            )

    def last_llm_call(self) -> int:
        """Return the id of the last model request, or 0."""
        row = self.conn.execute("SELECT MAX(id) AS id FROM llm_calls").fetchone()
        return row["id"] or 0

    def llm_tokens_since(self, call_id: int) -> int:
        """Return the tokens of the model requests after a request id.

        Args:
            call_id: Id of a request from ``last_llm_call``.

        Returns:
            The sum of the sent and the received tokens.
        """
        row = self.conn.execute(
            "SELECT SUM(prompt_tokens + completion_tokens) AS tokens FROM llm_calls WHERE id > ?",
            (call_id,),
        ).fetchone()
        return row["tokens"] or 0
