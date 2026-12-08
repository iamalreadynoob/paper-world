# `__main__.py`

Start the shell.

- `python -m paperworld` and the `paperworld` script run `main`.

## Module

**Methods**

| Name | Scope | Returns | Description |
| --- | --- | --- | --- |
| `main` | public | None | Open the global settings and run the shell |

### `main`

#### Arguments

None.

#### Instructions

1. Open the global store `settings.db` in `paperworld.config.config_dir` with `paperworld.store.Store`.
2. Make a `paperworld.shell.Shell` with the global store.
3. Run the shell with `Shell.run`.
4. Close the global store, also when an error occurs.
