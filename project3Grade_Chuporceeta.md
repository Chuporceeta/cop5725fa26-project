# Project 3 notes for Xabier Sienra

These notes list what worked, what cost points, tips that did not cost points, and what to take into the final project.

Graded commit: `v3` at `c10913e478` (2026-11-11 21:33).

## Score

| Area | Points | Out of | How the points were assigned |
|---|---|---|---|
| Workload selection | 10 | 10 |  |
| Baseline measurements | 15 | 15 |  |
| Tuning interventions | 25 | 25 |  |
| Post-tuning measurements | 15 | 15 |  |
| tuning.md narrative | 25 | 25 |  |
| Repo hygiene | 10 | 10 |  |
| Total | 100 | 100 | |

## What worked well

- `bench/queries/` has 7 files (2 lookup, 2 range, 2 agg, 1 join): `b01-lookup-author-by-name`, `b02-lookup-work-by-title`, `b03-range-works-by-year`, `b04-range-work_topics-by-score`, `b05-agg-work_topics-by-topic`, `b06-agg-works-by-type`, `b07-join-works-authorships`.
- `schema-changes.sql` creates partial on `idx_authors_name`, `idx_works_title`, `idx_works_year`, `idx_work_topics_score`, `idx_work_topics_topic`, `idx_works_type`, `idx_authorships_corresponding`, `idx_works_id_title`.
- Warm medians from the committed summary.csv files improved on b02-lookup-work-by-title: warm median 231.28 ms to 0.06 ms (3854.7x); b01-lookup-author-by-name: warm median 191.39 ms to 0.05 ms (3827.8x); b03-range-works-by-year: warm median 259.19 ms to 17.77 ms (14.6x).
- `tuning.md` is the narrative report. It is the place a reviewer reads hypotheses against the plans in `bench/before/` and `bench/after/`.
- `bench/before/` and `bench/after/` contain environment.txt, timings.csv, summary.csv, and a plan file per query.
- Repository: tag `v3` points at `c10913e478`, `bench/benchmark.py` matches the given script, and `.env` is not committed.

## Tips that did not cost points

- b04-range-work_topics-by-score.sql uses SELECT *. Listing the columns keeps the result stable when a table gains a column.

## Next steps, ordered by value

1. Carry the same measure-change-measure loop into the final project: keep EXPLAIN ANALYZE plans next to any schema change.
