# docs folder

`docs/` holds the traditional documentation of the project: the pages that a user of the code reads. hsrc is for the people and agents that change the code. `docs/` is for the people that use the code.

hsrc and `docs/` go parallel all the time. Each skill run that changes hsrc also changes the matching `docs/` pages, in the same run. No separate docs skill exists.

## Tools

The `docs/` folder follows the common practice of the Python community.

| Part | Tool | Why |
| --- | --- | --- |
| Generator | [Sphinx](https://www.sphinx-doc.org/) | The standard for Python projects: the Python documentation, PyPA and most libraries use it. |
| Page format | Markdown, through [MyST-Parser](https://myst-parser.readthedocs.io/) | The same format as hsrc. All Sphinx directives are available. |
| API reference | `sphinx.ext.autodoc` and `sphinx.ext.napoleon` | The reference comes from the docstrings, so it cannot go stale. |
| Structure | [Diátaxis](https://diataxis.fr/) | Four kinds of pages for four needs of the reader. |
| Changelog | [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) | One section for each release, written for people. |
| Hosting | [Read the Docs](https://readthedocs.org/), from `.readthedocs.yaml` | Free hosting for open source, with a version for each release. |
| Theme | [Furo](https://pradyunsg.me/furo/) | Clean, readable, light and dark modes. |

Build the docs, and stop on all warnings:

```sh
python -m pip install -r docs/requirements.txt
python -m sphinx -W --keep-going -b html docs docs/_build/html
```

Run the code examples in the pages, and in the docstrings:

```sh
python -m sphinx -b doctest docs docs/_build/doctest
python -m pytest --doctest-modules src
```

## Structure

```
docs/
├── conf.py               # Sphinx configuration
├── requirements.txt      # build dependencies
├── index.md              # landing page: introduction and the main toctree
├── tutorials/            # learning: a first complete task, step by step
├── how-to/               # goals: the steps for one real task
├── explanation/          # understanding: design, background, decisions
│   ├── index.md
│   └── architecture.md   # parallel with the hsrc SUMMARY.md files
├── reference/            # information: exact descriptions
│   ├── index.md
│   └── api/              # written by a script from the docstrings
└── changelog.md          # Keep a Changelog
```

| Path | Who writes it |
| --- | --- |
| `conf.py`, `requirements.txt`, `.gitignore`, `../.readthedocs.yaml` | `docs_scaffold.py` makes them one time. Then people own them. |
| `index.md` | `docs_scaffold.py` makes it. The skills write the introduction. |
| `tutorials/`, `how-to/`, `explanation/` | The skills and people. |
| `reference/index.md` | `docs_scaffold.py` makes it. The skills and people add pages, such as a configuration or CLI reference. |
| `reference/api/` | `docs_scaffold.py` only. Nobody edits it by hand. |
| `changelog.md` | The skills add entries. People make the releases. |

## Parallel with hsrc

Each hsrc part has a place in `docs/`. When a skill changes the hsrc part, the skill changes the `docs/` part in the same run.

| hsrc | docs | How |
| --- | --- | --- |
| Description of the root `SUMMARY.md` | Introduction of `docs/index.md` | Rewrite in plain words for a user. |
| `SUMMARY.md` of each folder | `docs/explanation/architecture.md` | One section for each folder, from the Description and the Architecture table. |
| Summary text under the `#` header of a mirror file | Module docstring in `src/` | Copy the first sentence. Add the details when they help a user. |
| Summary text under a `## class` header | Class docstring in `src/` | Copy the first sentence. |
| `Description` cell in a Methods table | First line of the function docstring | Copy the text, as a sentence. |
| Arguments table of a method | `Args:` section of the function docstring | One line for each argument, from the `Description` cell. |
| `Returns` cell in a Methods table | `Returns:` section of the function docstring | Tell what the value is, not only its type. |
| Instructions | Tutorials and how-to pages | Tell what the user sees and gets. Do not copy the steps. |
| `Value` cells with @ENV, @CONFIG and @CLI | `docs/reference/configuration.md` | One row for each value that a user can set, with its default. |
| `KEYWORDS.md`, `KNOWN_ISSUES.md`, LOCK lines | Nothing | These parts are for the people and agents that change the code. |

The API reference pages show the docstrings. Thus the docstrings are the bridge between hsrc and `docs/reference/api/`:

1. `implement` writes the docstrings from hsrc.
2. `sync` reads the docstrings as part of the code. When a docstring changes, `sync` changes the hsrc text that matches it.
3. `verifywarn` reports a docstring that does not agree with hsrc. `verifyedit` fixes the docstring.

## Docstrings

1. Use the Google style (`Args:`, `Returns:`, `Raises:`). `sphinx.ext.napoleon` reads it.
2. Every public module, class, method and function has a docstring. A name is public when no part of its dotted path starts with `_`. The class docstring covers `__init__`.
3. Do not write types in the docstring. The type hints give them, and autodoc shows them.
4. Do not use hsrc notation in a docstring: no `@KEYWORD`. Tell what the keyword does in normal words.
5. A `>>>` example in a docstring must pass `python -m pytest --doctest-modules src`.

## Page rules

1. Each page has one `#` header: the title of the page.
2. Write for a reader that does not know hsrc. Do not use hsrc notation: no `@KEYWORD`, no `- LOCK:` lines, no Instructions lists from hsrc.
3. Write plain English: short sentences, active voice, one word for one meaning. The approved word list of hsrc does not apply.
4. Put each page in one Diátaxis section, and keep to the purpose of the section. A tutorial does not explain the design. A how-to page does not teach the basics.
5. Do not make an empty section. Make the section folder and its `index.md` with the first page of the section. Then add the section to the toctree of `docs/index.md`, in this order: tutorials, how-to, explanation, reference, changelog.
6. Add each new page to the toctree of the `index.md` of its section. Sphinx shows a warning for a page that is in no toctree.
7. Link to the code with the MyST roles: {py:func}`package.module.function`, {py:class}`package.module.ClassName`.
8. Write code examples that work. Write the examples that give a result in `{doctest}` blocks, so that `sphinx -b doctest` checks them. The builder does not test plain `>>>` blocks.
9. Do not edit `docs/reference/api/`. Change the docstrings in `src/`, then run `docs_scaffold.py`.
10. The build with `-W` gives no warnings.

## LOCK lines in docs

A person can lock parts of a docs page, as in hsrc. In `docs/` a LOCK line is a MyST comment, so the built page does not show it.

```markdown
# Install

% LOCK: Do not change the "Supported platforms" section. Legal checked the text.
```

1. LOCK lines come directly after the `#` header, before all other text.
2. Each LOCK line starts with `% LOCK:`.
3. All other rules of [LOCK lines](README.md#lock-lines) apply.

## Changelog

`docs/changelog.md` follows Keep a Changelog.

1. New entries go under `## Unreleased`, in one of these groups: `### Added`, `### Changed`, `### Deprecated`, `### Removed`, `### Fixed`, `### Security`.
2. Write one entry for each change that a user can see. Do not write entries for internal changes.
3. Write the entry for the user: tell what changed for the user, not which file changed.
4. `implement`, `verifyedit` and `sync` add the entries, when their code change is a change that a user can see.
5. Only a person makes a release: the person moves the `Unreleased` entries under a new `## [x.y.z] - YYYY-MM-DD` header.

## API reference script

`scripts/docs_scaffold.py` in the plugin writes the mechanical parts of `docs/`:

```sh
python3 scripts/docs_scaffold.py <project root>          # write
python3 scripts/docs_scaffold.py <project root> --check  # check only
```

1. The script makes the starter files that do not exist. It never changes a starter file that exists.
2. The script writes `docs/reference/api/`: one page for each public module and package in `src/`, with the same folder structure. Each page holds an `automodule` directive and a toctree of its children. The script adds, changes and removes these pages.
3. The script does not write the pages that need judgement. A skill writes them.

| `src/` | `docs/reference/api/` |
| --- | --- |
| `shop/cleaning.py` | `shop/cleaning.md` |
| `shop/__init__.py` | `shop/index.md` |
| `shop/_helpers.py`, `shop/__main__.py` | No page: the module is private. |

## Linter

| Code | Finding |
| --- | --- |
| `HS106` | A required file of `docs/` is missing: `conf.py`, `requirements.txt`, `index.md`, `changelog.md`, `explanation/index.md`, `explanation/architecture.md` or `reference/index.md`. |
| `HS107` | The API reference pages are missing or out of date. Run `docs_scaffold.py`. |

The commit hook stops a commit on these errors.
