# paperworld

## Description

Run the paper agent: a shell with two levels, settings, project storage and a model client.

- The selection level lists, opens and makes projects.
- The project level runs the paper commands on one project.
- Each project is a folder in `projects_dir`, with a SQLite file for its state.

## Architecture

| Object | Kind | Description |
| --- | --- | --- |
| `__init__.py` | file | Give the package version, the author and the release date of the version. |
| `__main__.py` | file | Start the shell. |
| `errors.py` | file | Define the errors that the shell shows to the user. |
| `textui.py` | file | Format text tables and cards for the shell output. |
| `banner.py` | file | Make the header that the shell shows when it starts. |
| `config.py` | file | Find the value of each setting, and the source of the value. |
| `store.py` | file | Keep settings, papers, candidates and file records in a SQLite file. |
| `projects.py` | file | List, make and open the project folders. |
| `context.py` | file | Give the commands the settings, the open project, the model client and the output. |
| `llm.py` | file | Send requests to an OpenAI-compatible endpoint and get JSON data back. |
| `pdftext.py` | file | Get the text of a PDF file. |
| `prompts.py` | file | Write the messages that go to the model for each document and mode. |
| `shell.py` | file | Read the user commands and run them, at the selection level or at the project level. |
| `sources` | folder | Find papers on arXiv and get papers from other references. |
| `formats` | folder | Define, write, read and check the strict Markdown documents. |
| `commands` | folder | The slash commands of the shell. |

### `__init__.py`

Give the package version, the author and the release date of the version.

### `__main__.py`

Start the shell.

- Open the global settings file in `config_dir`.

### `errors.py`

Define the errors that the shell shows to the user.

- The shell catches `PaperWorldError` and shows the message. The shell does not stop.

### `textui.py`

Format text tables and cards for the shell output.

### `banner.py`

Make the header that the shell shows when it starts.

- The logo is a pixel art purple document with an orbital ring, next to the pixel art title `PAPER WORLD`.
- Below them, the header shows the version, the author and the release date.

### `config.py`

Find the value of each setting, and the source of the value.

- The order is: project file, global file, environment variable, default.
- The API key is never in a file. A setting gives the name of the environment variable with the key.

### `store.py`

Keep settings, papers, candidates and file records in a SQLite file.

- The global file and each project file use the same tables.

### `projects.py`

List, make and open the project folders.

### `context.py`

Give the commands the settings, the open project, the model client and the output.

### `llm.py`

Send requests to an OpenAI-compatible endpoint and get JSON data back.

- Ask for a JSON schema answer first. Use a JSON object answer when the endpoint does not accept a schema.
- Send the errors back to the model when the answer does not pass the checks.

### `pdftext.py`

Get the text of a PDF file.

### `prompts.py`

Write the messages that go to the model for each document and mode.

- The modes are `create`, `edit` and `clear`.

### `shell.py`

Read the user commands and run them, at the selection level or at the project level.

### `sources`

Find papers on arXiv and get papers from other references.

### `formats`

Define, write, read and check the strict Markdown documents.

### `commands`

The slash commands of the shell.
