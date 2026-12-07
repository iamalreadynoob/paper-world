# Keywords

<!-- hsrc:pseudo-keywords start · plugin 0.3.0 -->

**Pseudo keywords.** Every hsrc file can use these keywords. They come from the hsrc plugin. A script writes this part: do not edit it. To change a keyword for this project, define it again below.

| Keyword | Wraps | Meaning |
| --- | --- | --- |
| @LOAD_FILE(path, format, encoding="utf-8") |  | Read a file and change its content into data. |
| @SAVE_FILE(data, path, format, encoding="utf-8") |  | Change data into text and write the text to a file safely. |
| @HTTP_REQUEST(method, url, timeout=10) |  | Send one HTTP request and return the parsed JSON response. |
| @FETCH_ALL_PAGES(url) |  | Get all pages of a paged API and return all items in one list. |
| @DB_READ(query, params={}) |  | Run a read query on the database and return the rows. |
| @DB_WRITE | yes | Run write statements in one transaction, so that all changes stay or no change stays. |
| @VALIDATE(value, rules) |  | Check a value against many rules, and report all failures together. |
| @GUARD(condition, error) |  | Stop the method early when a required condition is false. |
| @RETRY(times=3, wait=1) | yes | Run steps again after a temporary failure. |
| @FALLBACK(error, value) | yes | Use a default result when a known error occurs. |
| @CLEAN_TABLE(dedupe=True, drop_na=True) |  | Make a raw table ready for use. |
| @INDEX_BY(items, key) |  | Make a dict that finds each item by its key. |
| @SUMMARIZE_BY(table, keys, measures) |  | Group a table and calculate one row of totals for each group. |
| @JOIN_ON(left, right, key, how="inner") |  | Join two tables on a key, and report the rows with no match. |
| @BATCH(items, size) | yes | Do steps on a large list in small parts. |
| @LOAD_CONFIG(path, format="toml") |  | Read the configuration, then make it complete and correct. |
| @LOGGING(level="INFO", log_file=None) |  | Set up logging for the full program, one time, at the start of the program. |
| @CONSTRUCT |  | Give a value to each module-level name of a file, from the Arguments table of `## Module`. |
| @CACHED(key) | yes | Calculate a result one time, then use the saved result. |
| @DISPATCH(key, handlers) |  | Select the handler for a key and run the handler. |
| @USING(resource) | yes | Open a resource, use it, and always close it. |
| @TIMED(label="steps") | yes | Measure how long steps take, and log the time. |

**Source keywords.** Use these only in the `Value` column of an Arguments table.

| Keyword | Meaning | Common Python forms |
| --- | --- | --- |
| @USER | The value comes from user input | `input()`, a form field |
| @ENV | The value comes from an environment variable | `os.environ`, `os.getenv` |
| @CONFIG | The value comes from a configuration file | `pyproject.toml`, `.ini`, `.yaml` |
| @CLI | The value comes from a command-line argument | `argparse`, `sys.argv` |

<!-- hsrc:pseudo-keywords end -->
