# `arxiv.py`

Search arXiv, get arXiv metadata and download arXiv PDF files.

- A result is a dict with the keys `arxiv_id`, `title`, `authors`, `year`, `abstract`, `source_url` and `pdf_url`.
- The arXiv API gives Atom XML.

## Module

**Arguments**

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `API_URL` | str | Address of the arXiv query API | `"https://export.arxiv.org/api/query"` |
| `PDF_URL` | str | Address of an arXiv PDF file, with the id | `"https://arxiv.org/pdf/{id}"` |
| `ABS_URL` | str | Address of an arXiv abstract page, with the id | `"https://arxiv.org/abs/{id}"` |
| `MIN_INTERVAL` | float | Shortest time in seconds between two requests | `3.0` |
| `TIMEOUT` | float | Time limit of one request, in seconds | `60.0` |
| `USER_AGENT` | str | User agent of the requests | `"paperworld/0.1"` |
| `FIELD_PREFIXES` | tuple[str, ...] | arXiv field prefixes that show a query in arXiv syntax | `("ti:", "abs:", "au:", "cat:", "all:", "co:", "jr:")` |
| `ATOM` | dict[str, str] | XML name spaces of the Atom feed | - |
| `_last_request` | float | Time of the last request, from the monotonic clock | `0.0` |

**Methods**

| Name | Scope | Returns | Description |
| --- | --- | --- | --- |
| `normalize_id` | public | str | Return the arXiv id of a reference, without the version |
| `paper_id` | public | str | Return the project paper id of an arXiv id |
| `build_query` | public | str | Make an arXiv query from a text, a category and a start year |
| `search` | public | list[dict] | Search arXiv and return the results |
| `fetch` | public | dict | Return the metadata of one arXiv paper |
| `parse_feed` | public | list[dict] | Read the results from an Atom feed |
| `download` | public | None | Download the PDF file of one arXiv paper |
| `_request` | private | httpx.Response | Send one GET request to arXiv, with the wait between requests |

### `normalize_id`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `raw` | str | arXiv id, `arXiv:` id, or arXiv address | - |

#### Instructions

1. Remove the spaces at the start and at the end of `raw`.
2. Remove an `arXiv:` prefix, and the address part before `/abs/` or `/pdf/`.
3. Remove a `.pdf` end and a version end such as `v2`.
4. Return the id.

### `paper_id`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `arxiv_id` | str | arXiv id without version | - |

#### Instructions

1. Return `arxiv-` and `arxiv_id`, with each `/` changed to `_`.

### `build_query`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `text` | str | Plain text, or a query in arXiv syntax | - |
| `category` | str \| None | arXiv category, for example `cs.LG` | `None` |
| `since` | int \| None | First year of the results | `None` |

#### Instructions

1. If `text` has a prefix from `FIELD_PREFIXES`, use `text` in parentheses as the query.
2. Otherwise, join each word of `text` as `all:<word>` with `AND`.
3. If `category` is not empty, add `AND cat:<category>`.
4. If `since` is not None, add `AND submittedDate:[<since>01010000 TO 299912312359]`.
5. Return the query.

### `search`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `query` | str | Query in arXiv syntax | - |
| `max_results` | int | Largest number of results | - |

#### Instructions

1. Get the feed with `_request` from `API_URL`, with `search_query`, `start` 0, `max_results` and `sortBy` relevance.
2. Return the results from `parse_feed`.

### `fetch`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `arxiv_id` | str | arXiv id without version | - |

#### Instructions

1. Get the feed with `_request` from `API_URL`, with `id_list` set to `arxiv_id`.
2. Get the results from `parse_feed`.
3. @GUARD(there is one result, `PaperWorldError`: arXiv has no paper with the id).
4. Return the first result.

### `parse_feed`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `xml_text` | str | Atom XML of the arXiv API | - |

#### Instructions

1. Parse `xml_text` as XML.
2. For each `entry`:
   1. If the entry has no `id` address with `/abs/`, go to the next entry. Otherwise, get the arXiv id with `normalize_id`.
   2. If the arXiv id is already in the results, go to the next entry.
   3. Get the title and the abstract, with each group of whitespace changed to one space.
   4. Get the author names, the year of `published`, and the address of the `pdf` link.
   5. Use `ABS_URL` as `source_url`, and `PDF_URL` when the entry has no `pdf` link.
   6. Add the result.
3. Return the results.

### `download`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `arxiv_id` | str | arXiv id without version | - |
| `dest` | Path | Path of the PDF file to write | - |

#### Instructions

1. Get the file with `_request` from `PDF_URL` with `arxiv_id`.
2. @GUARD(the content starts with `%PDF`, `PaperWorldError`: the answer is not a PDF file).
3. Make the parent folders of `dest`, then write the content to `dest`.

### `_request`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `url` | str | Request address | - |
| `params` | dict \| None | Query parameters | `None` |

#### Instructions

1. @RETRY(times=3, wait=3):
   1. Wait until `MIN_INTERVAL` seconds have passed since the last request.
   2. Send a GET request to `url` with `params`, `USER_AGENT`, `TIMEOUT` and redirects.
   3. Record the time of the request.
   4. If the status code is 400 or more, raise an HTTP error.
2. If all tries fail, raise `PaperWorldError` with the error.
3. Return the response.
