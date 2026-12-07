# Pseudo keywords (draft)

Pseudo keywords are the standard keywords of the hsrc syntax. Each action keyword is a name for a process of more than one step that Python code does often. Every hsrc file can use them. A `KEYWORDS.md` file can override them (see [keywords-file.md](keywords-file.md#scope-and-override)).

This list is a draft. Review it, then remove, rename or add keywords. Keep the list small.

- An action keyword covers a full process. It does not copy one Python statement such as `if`, `for` or `return`. Write those actions with words from the approved word list.
- A keyword can stand anywhere in a step: "Save the report with @SAVE_FILE(`report`, `out_path`, csv)."
- A keyword with "Run the nested steps." in its Instructions wraps nested steps. Write the nested steps below the keyword (see [instructions.md](instructions.md#nested-steps)).
- A source keyword goes only in the `Value` column of an Arguments table (see [Source keywords](#source-keywords)).
- This file uses the `##` and `###` levels of the `KEYWORDS.md` template. A parser can read it as a keywords file.
- The root `hsrc/KEYWORDS.md` of each project shows these keywords in two tables at the top (see [keywords-file.md](keywords-file.md#root-keywordsmd)). The first sentence of each Description becomes the `Meaning` in that table, so make the first sentence complete.

| Keyword | Group | Wraps | Covers |
| --- | --- | --- | --- |
| @LOAD_FILE | Files | | Check, open, parse and close a file |
| @SAVE_FILE | Files | | Format data and write a file safely |
| @HTTP_REQUEST | Network | | Send a request, check the status, parse JSON |
| @FETCH_ALL_PAGES | Network | | Get all pages of a paged API |
| @DB_READ | Database | | Open a session, run a read query, close |
| @DB_WRITE | Database | yes | Run writes in one transaction, commit or roll back |
| @VALIDATE | Checks | | Check all rules, report all failures together |
| @GUARD | Checks | | Stop early when a condition is false |
| @RETRY | Errors | yes | Run steps again after a failure, with a growing wait |
| @FALLBACK | Errors | yes | Use a default result when a known error occurs |
| @CLEAN_TABLE | Data | | Normalize names and values, remove bad rows |
| @INDEX_BY | Data | | Make a dict from a list, by key |
| @SUMMARIZE_BY | Data | | Group rows and calculate totals |
| @JOIN_ON | Data | | Join two tables and report the rows with no match |
| @BATCH | Data | yes | Do steps on a large list in small parts |
| @LOAD_CONFIG | Setup | | Read, complete and check the configuration |
| @LOGGING | Setup | | Set up logging for the full program, one time |
| @CONSTRUCT | Setup | | Give values to the module-level names of a file |
| @CACHED | Structure | yes | Calculate one time, then use the saved result |
| @DISPATCH | Structure | | Select a handler by key and run it |
| @USING | Structure | yes | Open a resource, use it, always close it |
| @TIMED | Structure | yes | Measure and log how long steps take |

## LOAD_FILE(path, format, encoding="utf-8")

### Description

Read a file and change its content into data.

- `format` is `csv`, `json`, `yaml`, `toml` or `text`.
- `csv` gives a table. `json`, `yaml` and `toml` give a dict or a list. `text` gives a string.

### Instructions

1. If no file is at `path`, raise `FileNotFoundError`.
2. Open the file with `encoding`.
3. Parse the content as `format`.
4. Close the file, also when an error occurs.
5. Return the data.

## SAVE_FILE(data, path, format, encoding="utf-8")

### Description

Change data into text and write the text to a file safely.

- The old file stays complete until the new file is fully written.

### Instructions

1. Make the parent folders of `path` when they do not exist.
2. Format `data` as `format`.
3. Write the text to a temporary file in the same folder, with `encoding`.
4. Replace the file at `path` with the temporary file.

## HTTP_REQUEST(method, url, timeout=10)

### Description

Send one HTTP request and return the parsed JSON response.

### Instructions

1. Send a `method` request to `url`, with a time limit of `timeout` seconds.
2. If the status code is 400 or more, raise an HTTP error with the status code and `url`.
3. Parse the response body as JSON.
4. Return the parsed body.

## FETCH_ALL_PAGES(url)

### Description

Get all pages of a paged API and return all items in one list.

### Instructions

1. Set the page address to `url`.
2. While there is a page address:
   1. Get the page with @HTTP_REQUEST(GET, page address).
   2. Add the items of the page to the result list.
   3. Set the page address to the address of the next page, or to empty when there is no next page.
3. Return the result list.

## DB_READ(query, params={})

### Description

Run a read query on the database and return the rows.

### Instructions

1. Open a database session.
2. Run `query` with `params` as bound values, not as text in the query.
3. Change each row into a dict.
4. Close the session, also when an error occurs.
5. Return the rows.

## DB_WRITE

### Description

Run write statements in one transaction, so that all changes stay or no change stays.

### Instructions

1. Open a database session and start a transaction.
2. Run the nested steps.
3. If all nested steps succeed, commit the transaction.
4. If an error occurs, roll back the transaction and raise the error again.
5. Close the session.

## VALIDATE(value, rules)

### Description

Check a value against many rules, and report all failures together.

### Instructions

1. Make an empty list of errors.
2. For each rule in `rules`:
   1. If `value` does not obey the rule, add a message to the list of errors.
3. If the list of errors is not empty, raise `ValueError` with all messages.

## GUARD(condition, error)

### Description

Stop the method early when a required condition is false.

### Instructions

1. If `condition` is false:
   1. Log the reason as a warning.
   2. Raise `error`.

## RETRY(times=3, wait=1)

### Description

Run steps again after a temporary failure.

- The wait time doubles after each failure.

### Instructions

1. For each try, up to `times` tries:
   1. Run the nested steps.
   2. If the nested steps succeed, return the result.
   3. Log the error as a warning.
   4. Wait for `wait` seconds, then double `wait`.
2. Raise the last error.

## FALLBACK(error, value)

### Description

Use a default result when a known error occurs.

### Instructions

1. Run the nested steps.
2. If `error` occurs:
   1. Log the error message as a warning.
   2. Use `value` as the result.
3. Return the result.

## CLEAN_TABLE(dedupe=True, drop_na=True)

### Description

Make a raw table ready for use.

### Instructions

1. Change the column names to snake_case.
2. Remove the spaces at the start and at the end of text values.
3. If `dedupe`, remove duplicate rows.
4. If `drop_na`, remove the rows with empty values.
5. Return the table.

## INDEX_BY(items, key)

### Description

Make a dict that finds each item by its key.

### Instructions

1. Make an empty dict.
2. For each item in `items`:
   1. Get the value of `key` from the item.
   2. If the dict already has the value, raise a duplicate-key error.
   3. Add the item to the dict under the value.
3. Return the dict.

## SUMMARIZE_BY(table, keys, measures)

### Description

Group a table and calculate one row of totals for each group.

- `measures` gives an operation for each column, such as sum, mean or count.

### Instructions

1. Group the rows of `table` by `keys`.
2. For each group, calculate each column in `measures` with its operation.
3. Sort the result by `keys`.
4. Return the result table.

## JOIN_ON(left, right, key, how="inner")

### Description

Join two tables on a key, and report the rows with no match.

### Instructions

1. Join `left` and `right` on `key` with the `how` method.
2. Count the rows of `left` and `right` that have no match.
3. If the count is more than 0, log the count as a warning.
4. Return the joined table.

## BATCH(items, size)

### Description

Do steps on a large list in small parts.

### Instructions

1. Split `items` into lists of `size` items. The last list can be smaller.
2. For each list:
   1. Run the nested steps.

## LOAD_CONFIG(path, format="toml")

### Description

Read the configuration, then make it complete and correct.

### Instructions

1. Read the configuration with @LOAD_FILE(`path`, `format`).
2. For each key with an environment variable of the same name, use the environment value.
3. Add the default value for each missing key.
4. Check the required keys with @VALIDATE.
5. Return the configuration.

## LOGGING(level="INFO", log_file=None)

### Description

Set up logging for the full program, one time, at the start of the program.

- After this, each module gets its own logger by its module name (`logging.getLogger(__name__)`).
- All loggers use the format and the handlers that this keyword sets.

### Instructions

1. If logging is already set up, stop.
2. Set the level of the root logger to `level`.
3. Add a console handler that writes the time, the level, the logger name and the message.
4. If `log_file` is given:
   1. Make the parent folders of `log_file` when they do not exist.
   2. Add a file handler for `log_file`, with the same format.

## CONSTRUCT

### Description

Give a value to each module-level name of a file, from the Arguments table of `## Module`.

- Use this keyword in the **Instructions** of `## Module` (see [source-file.md](source-file.md#rules)).
- A value is static, or comes from a source keyword in the `Value` column, such as @ENV.
- An environment variable has the same name as the module-level name.

### Instructions

1. For each row in the **Arguments** table of `## Module`:
   1. If the `Value` cell has a source keyword, read the value from that source.
   2. If the source gives no value, use the default value of the cell.
   3. If there is no value and no default value, raise an error with the name.
   4. Convert the value to the type in the `Type` cell.
   5. Set the module-level name to the value.

## CACHED(key)

### Description

Calculate a result one time, then use the saved result.

### Instructions

1. If the cache has `key`, return the saved result.
2. Run the nested steps.
3. Save the result in the cache under `key`.
4. Return the result.

## DISPATCH(key, handlers)

### Description

Select the handler for a key and run the handler.

### Instructions

1. Find the handler for `key` in `handlers`.
2. If no handler is found, raise an error with `key` and the known keys.
3. Call the handler.
4. Return the result of the handler.

## USING(resource)

### Description

Open a resource, use it, and always close it.

- Examples: a file, a network connection, a lock.

### Instructions

1. Open `resource`.
2. Run the nested steps.
3. Close `resource`, also when an error occurs.

## TIMED(label="steps")

### Description

Measure how long steps take, and log the time.

### Instructions

1. Record the start time.
2. Run the nested steps.
3. Log `label` and the time that the nested steps took.
4. Return the result of the nested steps.

## Source keywords

Source keywords go only in the `Value` column of an Arguments table. They tell where a value comes from when the value comes from outside the code.

| Keyword | Meaning | Common Python forms |
| --- | --- | --- |
| @USER | The value comes from user input | `input()`, a form field |
| @ENV | The value comes from an environment variable | `os.environ`, `os.getenv` |
| @CONFIG | The value comes from a configuration file | `pyproject.toml`, `.ini`, `.yaml` |
| @CLI | The value comes from a command-line argument | `argparse`, `sys.argv` |
