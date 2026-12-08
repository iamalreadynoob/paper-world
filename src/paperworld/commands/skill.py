"""The ``/skill`` command: make a Claude Code skill from the project files.

The skill folder is ``skills/<name>/``, with ``SKILL.md`` and a
``references`` folder. ``SKILL.md`` starts with YAML front matter: ``name``
and ``description``. The ``references`` folder holds a copy of ``IDEA.md``
and ``ACTIONS.md``, and one file for each source paper. The source papers
have the verdict ``adopt`` or ``maybe``. When the setting ``skill.min_score``
has a value, they must also have a score of that value or more.
``skill.min_score`` uses the value of ``actionable.min_score`` when it has no
value. Each run makes the skill folder again.
"""

from __future__ import annotations

import re
import shutil
from typing import TYPE_CHECKING

from paperworld import llm, prompts
from paperworld.commands.actionable import (
    actions_path,
    below_threshold_message,
    collect,
    no_sources_message,
    select_sources,
)
from paperworld.commands.documents import read_text
from paperworld.commands.extract import summary_path
from paperworld.commands.idea import idea_path
from paperworld.errors import UsageError
from paperworld.formats.markdown import join_frontmatter, render_bullets
from paperworld.formats.schema import check_schema, text

if TYPE_CHECKING:
    from paperworld.context import Context

NAME_PATTERN: re.Pattern[str] = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
MAX_DESCRIPTION: int = 1024
SCHEMA: dict = {
    "type": "object",
    "additionalProperties": False,
    "required": ["name", "description", "body"],
    "properties": {"name": text(64), "description": text(), "body": text()},
}
THRESHOLD_KEY: str = "skill.min_score"


def check_skill(data: dict, name: str | None = None) -> list[str]:
    """Return the errors of skill data.

    Args:
        data: Skill data.
        name: Skill name from the user, or None.

    Returns:
        One message for each error; an empty list when the data is correct.
    """
    errors = check_schema(data, SCHEMA)
    if errors:
        return errors
    if name is None and not NAME_PATTERN.match(data["name"]):
        errors.append("name must be lowercase words joined with '-', for example rag-eval-guide")
    if len(data["description"]) > MAX_DESCRIPTION:
        errors.append(f"description has more than {MAX_DESCRIPTION} characters")
    if data["body"].lstrip().startswith("---"):
        errors.append("body must not start with front matter")
    return errors


def render_skill(data: dict) -> str:
    """Write the text of ``SKILL.md``.

    Args:
        data: Skill data.
    """
    meta = {"name": data["name"], "description": " ".join(data["description"].split())}
    return join_frontmatter(meta, data["body"].strip() + "\n")


def reference_text(summary_text: str, evaluation: dict) -> str:
    """Write the reference file of one source paper.

    Args:
        summary_text: Text of the ``SUMMARY.md`` of the paper.
        evaluation: Evaluation data of the paper.
    """
    return summary_text.rstrip() + f"\n\n## What to take\n\n{render_bullets(evaluation['take'])}\n"


def run(ctx: Context, args: list[str]) -> None:
    """Run the ``/skill`` command.

    Args:
        ctx: Command context.
        args: Optional skill name.
    """
    project = ctx.require_project()
    if len(args) > 1:
        raise UsageError("Give at most one skill name: /skill [<name>]")
    name = args[0] if args else None
    if name is not None and (not NAME_PATTERN.match(name) or len(name) > 64):
        raise UsageError(
            "A skill name is lowercase words joined with '-', for example rag-eval-guide."
        )
    idea_text = read_text(idea_path(project))
    actions_text = read_text(actions_path(project))
    if not idea_text or not actions_text:
        raise UsageError("The skill needs IDEA.md and ACTIONS.md. Run /idea and /actionable first.")
    evaluated = collect(project)
    min_score = ctx.settings.get_score(THRESHOLD_KEY)
    sources, _ = select_sources(evaluated, min_score)
    if not sources:
        raise UsageError(no_sources_message(min_score, THRESHOLD_KEY))
    references = ["references/IDEA.md", "references/ACTIONS.md"]
    references += [f"references/{paper['id']}.md" for paper, _ in sources]
    blocks = [
        f"Project idea:\n{idea_text}",
        f"Actions:\n{actions_text}",
        *[
            f"=== Paper {p['id']} ===\n{read_text(summary_path(project, p['id']))}"
            for p, _ in sources
        ],
        "Reference files of the skill:\n" + "\n".join(references),
    ]
    if name:
        blocks.append(f"Use the skill name: {name}")
    messages = prompts.build_messages("skill", "create", "\n\n".join(blocks))
    ctx.write("Writing the skill...")
    data = llm.generate(
        ctx.llm, "skill", messages, "SKILL.md", SCHEMA, lambda d: check_skill(d, name)
    )
    if name:
        data["name"] = name
    folder = project.path("skills", data["name"])
    if folder.exists():
        shutil.rmtree(folder)
    (folder / "references").mkdir(parents=True)
    (folder / "SKILL.md").write_text(render_skill(data), encoding="utf-8")
    (folder / "references" / "IDEA.md").write_text(idea_text, encoding="utf-8")
    (folder / "references" / "ACTIONS.md").write_text(actions_text, encoding="utf-8")
    for paper, evaluation in sources:
        summary_text = read_text(summary_path(project, paper["id"]))
        (folder / "references" / f"{paper['id']}.md").write_text(
            reference_text(summary_text, evaluation), encoding="utf-8"
        )
    ctx.write(f"Wrote {project.relative(folder)}/ with {len(references)} reference files.")
    message = below_threshold_message(evaluated, min_score)
    if message:
        ctx.write(message)
    ctx.write("Copy the folder to .claude/skills/ of a repository to use it in Claude Code.")
