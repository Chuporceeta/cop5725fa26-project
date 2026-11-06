# Project 2 notes for Xabier Sienra

These notes list what worked, what cost points, tips that did not cost points, and what to do before Project 3.

Graded commit: `v2` at `86bff8bd2e` (2026-10-22 20:03 EDT).

## Score

| Area | Points | Out of | How the points were assigned |
|---|---|---|---|
| Query coverage | 30 | 30 |  |
| Query craftsmanship | 20 | 20 |  |
| Naive vs window (a07a, a07b) | 15 | 15 |  |
| Analytics script and README | 15 | 15 |  |
| Documentation (root README) | 10 | 10 |  |
| Repo hygiene | 9 | 10 | -1: repeat error from Project 1, `load.py` has no retry or backoff on its downloads |
| Total | 99 | 100 | |

## What worked well

- All 10 queries in `analytics/` ran without an error and returned rows.
- These required patterns appear in separate files, one question per file: top-N per group in `a02-top-n-per-group` (a rank function with `PARTITION BY`); running total in `a01-running-totals` (a window aggregate with `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`); period-over-period in `a03-period-over-period` (`lag()` or `lead()`); cumulative distribution in `a04-cumulative-distribution` (`cume_dist()` or `percent_rank()`); multi-step transformation in `a06-cte-pipeline` (a chain of CTEs); deduplication in `a08-deduplication` (`row_number()` filtered on its rank).
- The naive and window forms are in separate files, `a07a-naive` and `a07b-window` with the same Question line, so each runs and times on its own.
- Your own-choice queries go beyond the required patterns: `a09` asks "For each institution, how does it publication output each year compare to its historical average up to that point?"; `a10` asks "For each year, which work was cited the most by works published that year in each subfield? (tiebreak w/total reference count)".
- The root README has a Project 2 section with the run command and a pointer to `analytics/README.md`, which the page asks for.
- Repository: `run_queries.py` matches the file on the project page, no `.env` is committed, the `v2` tag points at the graded commit.

## Repeat errors from Project 1

Each repeat error costs 1 point in repo hygiene. An error counts when your Project 1 note raised it and the `v2` files still show it.

### `load.py` has no retry or backoff on its downloads

Your Project 1 note raised this under "Tips that did not cost points". Cost: 1 point.

Wrap each download in a loop that tries 3 times and waits longer after each failure, so one dropped connection does not end a load that takes minutes. For example:

```python
for attempt in range(1, 4):
    try:
        urllib.request.urlretrieve(url, temporary_path)
        break
    except OSError:
        if attempt == 3:
            raise
        time.sleep(2 * attempt)
```

## Tips that did not cost points

- The example header on the page has a third line, `-- Project 2 requirement: top-N per group`, which names the pattern a file covers. `a07a`, `a07b`, `a09`, and `a10` have no such line. The line lets a reader match each file to the page's table.
- The page asks for comments past the header ("a `--` line above a CTE or a window clause costs one line"). None of your 10 files has a comment below the header. A line above each CTE and window clause saves you from re-deriving the logic when you return to the query.
- `a08` uses `SELECT *` or `alias.*`. Listing the columns in the final `SELECT` keeps the result stable when a table gains a column and shows a reader what the query returns.

## Before Project 3

- Project 3 repeats the a07a and a07b comparison at a larger scale. `bench/benchmark.py` runs each query 5 times under `EXPLAIN (ANALYZE, BUFFERS, VERBOSE)` and saves the plan, so keep your two a07 plans and the `Execution Time` values as your first before and after pair.
- Pick your candidates for `bench/queries/` from the Project 2 files. Project 3 asks for 5 to 10 `SELECT` queries, one statement per file, starting at `b01-...sql`, and the slowest of your analytics queries are the ones an index or a rewrite can change.
- Project 3 runs `uv sync` and then `uv run --env-file .env ...`, so every package your scripts import must be in `pyproject.toml`. Check that `psycopg[binary]` and `loguru` are listed.
- Project 3 asks for a loader that stops at a row cap you set in an environment variable (for example `MAX_ROWS`), sized so a fresh load takes about 10 minutes. State the default cap and the measured load time in README.md.

## Next steps, ordered by value

1. Add retry with backoff to the downloads in `load.py`. This is a Project 1 repeat error and costs 1 point.
2. Add a `-- Project 2 requirement:` line to each query header.
3. Add `--` comments above each CTE and window clause.
4. Replace `SELECT *` with explicit column lists.
5. Follow the Before Project 3 list when you start `bench/`.
