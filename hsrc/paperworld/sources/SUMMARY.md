# sources

## Description

Find papers and get their PDF files.

- Search arXiv with keyword queries, and download the PDF files of the results.
- Change a reference (a PDF path, an arXiv id, a DOI or a URL) into a paper record.

## Architecture

| Object | Kind | Description |
| --- | --- | --- |
| `__init__.py` | file | Mark the folder as a package. |
| `arxiv.py` | file | Search arXiv, get arXiv metadata and download arXiv PDF files. |
| `resolve.py` | file | Find the kind of a reference and add the paper to the project. |

### `__init__.py`

Mark the folder as a package.

### `arxiv.py`

Search arXiv, get arXiv metadata and download arXiv PDF files.

- Wait at least 3 seconds between two requests to arXiv, as the arXiv API rules tell.

### `resolve.py`

Find the kind of a reference and add the paper to the project.

- The kinds are `pdf`, `arxiv`, `doi` and `url`.
- A paper with no PDF file gets the status `needs-pdf`. The user can attach a PDF file later.
