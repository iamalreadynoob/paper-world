# `pdftext.py`

Get the text of a PDF file.

- The model endpoint gets text, not PDF files. Thus the code changes each PDF file into text first.

## Module

**Methods**

| Name | Scope | Returns | Description |
| --- | --- | --- | --- |
| `pdf_to_text` | public | str | Return the text of all pages of a PDF file, cut to a length |
| `pdf_title` | public | str \| None | Return the title in the metadata of a PDF file, or None |

### `pdf_to_text`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `path` | Path | PDF file | - |
| `max_chars` | int | Largest number of characters to return | - |

#### Instructions

1. @USING(the PDF file at `path`, opened with `pymupdf`):
   1. Get the text of each page.
2. Join the page texts with an empty line between them.
3. @GUARD(the text is not empty, `PaperWorldError`: the PDF file has no text layer).
4. If the text has more than `max_chars` characters, cut the text and add a line that tells the cut.
5. Return the text.

### `pdf_title`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `path` | Path | PDF file | - |

#### Instructions

1. @FALLBACK(`Exception`, None):
   1. @USING(the PDF file at `path`, opened with `pymupdf`):
      1. Get the `title` value of the metadata.
2. Return the title when it is not empty. Otherwise return None.
