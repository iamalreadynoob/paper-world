# `resolve.py`

Find the kind of a reference and add the paper to the project.

- The kinds are `pdf` (a local file), `arxiv` (an arXiv id or address), `doi` and `url`.
- A paper id starts with its kind: `arxiv-2401.12345`, `doi-10.1000-xyz`, `url-example.org-paper`, `pdf-my-paper`.
- A paper gets the status `ready` when its PDF file is in the project, and `needs-pdf` when not.

## Module

**Arguments**

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `KINDS` | tuple[str, ...] | Kinds of reference | `("pdf", "arxiv", "doi", "url")` |
| `ARXIV_ID` | re.Pattern | Pattern of a new or old arXiv id, with an optional version | - |
| `ARXIV_URL` | re.Pattern | Pattern of an arXiv abstract or PDF address | - |
| `DOI` | re.Pattern | Pattern of a DOI, with an optional `doi.org` address | - |
| `ARXIV_DOI_PREFIX` | str | DOI prefix of arXiv papers, in lowercase | `"10.48550/arxiv."` |
| `PDF_NAME` | str | File name of the PDF file in a paper folder | `"paper.pdf"` |

**Methods**

| Name | Scope | Returns | Description |
| --- | --- | --- | --- |
| `detect_kind` | public | str | Return the kind of a reference |
| `slug` | public | str | Make a short id part from a text |
| `download_pdf` | public | bool | Download a PDF file from an address, if the address gives a PDF file |
| `add_arxiv` | public | dict | Add an arXiv paper to the project and download its PDF file |
| `add_reference` | public | dict | Add a paper from a reference of any kind |
| `attach_pdf` | public | dict | Copy a local PDF file to a paper that has no PDF file |

### `detect_kind`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `ref` | str | Reference from the user | - |

#### Instructions

1. If `ref` is a path to a file that ends with `.pdf`, return `pdf`.
2. If `ref` matches `ARXIV_ID` or `ARXIV_URL`, return `arxiv`.
3. If `ref` matches `DOI`, return `doi`.
4. If `ref` starts with `http://` or `https://`, return `url`.
5. Raise `UsageError`: the kind is not known, and the user can give `--kind`.

### `slug`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `text` | str | Text to change | - |
| `limit` | int | Largest number of characters | `60` |

#### Instructions

1. Change each group of characters that are not letters, digits, `.` or `_` to `-`.
2. Remove `-` and `.` at the start and at the end.
3. Return the first `limit` characters, in lowercase.

### `download_pdf`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `url` | str | Address of the file | - |
| `dest` | Path | Path of the PDF file to write | - |

#### Instructions

1. @FALLBACK(`httpx.HTTPError`, false):
   1. Send a GET request to `url`, with redirects and the arXiv `USER_AGENT`.
   2. If the status code is 400 or more, or the content does not start with `%PDF`, return false.
   3. Make the parent folders of `dest`, then write the content to `dest`.
   4. Return true.

### `add_arxiv`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `project` | Project | Open project | - |
| `arxiv_id` | str | arXiv id without version | - |
| `meta` | dict \| None | Search result with the metadata, or None to get the metadata from arXiv | `None` |

#### Instructions

1. Make the paper id with `paperworld.sources.arxiv.paper_id`.
2. @GUARD(the project has no paper with the id, `UsageError`).
3. If `meta` is None, get the metadata with `paperworld.sources.arxiv.fetch`.
4. Download the PDF file to the paper folder with `paperworld.sources.arxiv.download`.
5. Add the paper with the status `ready` and the kind `arxiv` with `Store.add_paper`.
6. Return the paper.

### `add_reference`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `project` | Project | Open project | - |
| `ref` | str | Reference from the user | - |
| `kind` | str \| None | Kind from `--kind`, or None to find the kind | `None` |

#### Instructions

1. If `kind` is None, get the kind from `detect_kind`. Otherwise, @GUARD(`kind` is in `KINDS`, `UsageError`).
2. If the kind is `arxiv`, return the paper from `add_arxiv` with the id from `paperworld.sources.arxiv.normalize_id`.
3. If the kind is `doi`:
   1. Remove the `doi.org` address part from `ref`.
   2. If the DOI starts with `ARXIV_DOI_PREFIX`, return the paper from `add_arxiv` with the rest of the DOI.
   3. Set the paper id to `doi-` and the `slug` of the DOI. Set the source address to `https://doi.org/` and the DOI.
4. If the kind is `url`, set the paper id to `url-` and the `slug` of the address without the scheme. Set the source address to `ref`.
5. If the kind is `pdf`:
   1. @GUARD(the file `ref` exists, `UsageError`).
   2. Set the paper id to `pdf-` and the `slug` of the file name without the extension.
6. @GUARD(the project has no paper with the id, `UsageError`).
7. If the kind is `pdf`, copy the file to the paper folder. Set the title from `paperworld.pdftext.pdf_title`, or the file name.
8. Otherwise, try to get the PDF file with `download_pdf` from the source address. The title is empty.
9. Set the status to `ready` when the paper folder has the PDF file, and to `needs-pdf` when not.
10. Add the paper with `Store.add_paper`, and return the paper.

### `attach_pdf`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `project` | Project | Open project | - |
| `paper_id` | str | Id of a paper in the project | - |
| `pdf_path` | Path | Local PDF file | - |

#### Instructions

1. @GUARD(the project has the paper, `UsageError`).
2. @GUARD(`pdf_path` is a file, `UsageError`).
3. Copy the file to the paper folder as `PDF_NAME`.
4. Set the status of the paper to `ready` with `Store.update_paper`.
5. Return the changed paper.
