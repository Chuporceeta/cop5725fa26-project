# Project 3 Tuning

## Test Environment

`load.py` was run with `MAX_ROWS=500000`. As a very limited amount of data can be retrieved from OpenAlex in a single run (tables range from ~2,000 to ~50,000 rows), the number of rows was artificially scaled up to the limit of 500,000. A full run of `load.py` takes about 6.5 minutes on my machine.

PostgreSQL runs on the CISE Storm server. This is a shared server, and is a different machine than the one running `benchmark.py` (my machine).

| Setting                         | Value                                                                                                                                |
| ------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------ |
| postgresql_version              | PostgreSQL 9.6.24 on x86_64-pc-linux-gnu (Debian 9.6.24-1.pgdg90+1), compiled by gcc (Debian 6.3.0-18+deb9u1) 6.3.0 20170516, 64-bit |
| database_size                   | 1230 MB                                                                                                                              |
| shared_buffers                  | 128MB                                                                                                                                |
| effective_cache_size            | 4GB                                                                                                                                  |
| work_mem                        | 4MB                                                                                                                                  |
| random_page_cost                | 4                                                                                                                                    |
| seq_page_cost                   | 1                                                                                                                                    |
| max_parallel_workers_per_gather | 0                                                                                                                                    |
| jit                             | off? (was not reported)                                                                                                              |
| default_statistics_target       | 100                                                                                                                                  |
| autovacuum                      | on                                                                                                                                   |
| track_io_timing                 | off                                                                                                                                  |
| server_started                  | 2026-11-06 15:04:23.862647+00                                                                                                        |
| client_os                       | Windows-11-10.0.26300-SP0                                                                                                            |
| client_python                   | 3.13.1                                                                                                                               |

| Table        | Size                | Last Analyze                  |
| ------------ | ------------------- | ----------------------------- |
| affiliations | 500000 rows, 106 MB | 2026-11-09 19:39:03.897341+00 |
| authors      | 485400 rows, 74 MB  | 2026-11-09 19:37:46.797622+00 |
| authorships  | 500000 rows, 111 MB | 2026-11-09 19:38:07.569569+00 |
| citations    | 500000 rows, 109 MB | 2026-11-09 19:40:43.995856+00 |
| funders      | 498060 rows, 89 MB  | 2026-11-09 19:41:09.507457+00 |
| funding      | 500000 rows, 116 MB | 2026-11-09 19:41:22.186254+00 |
| institutions | 493650 rows, 89 MB  | 2026-11-09 19:38:28.4598+00   |
| locations    | 500000 rows, 106 MB | 2026-11-09 19:39:47.356096+00 |
| sources      | 496512 rows, 94 MB  | 2026-11-09 19:39:15.347395+00 |
| topics       | 499647 rows, 96 MB  | 2026-11-09 19:40:19.062194+00 |
| work_topics  | 500000 rows, 113 MB | 2026-11-09 19:40:27.665034+00 |
| works        | 487660 rows, 118 MB | 2026-11-09 19:41:32.070792+00 |

| Index             | Table        | Size  |
| ----------------- | ------------ | ----- |
| affiliations_pkey | affiliations | 58 MB |
| authors_pkey      | authors      | 35 MB |
| authorships_pkey  | authorships  | 59 MB |
| citations_pkey    | citations    | 61 MB |
| funders_pkey      | funders      | 39 MB |
| funding_pkey      | funding      | 68 MB |
| institutions_pkey | institutions | 37 MB |
| locations_pkey    | locations    | 58 MB |
| sources_pkey      | sources      | 39 MB |
| topics_pkey       | topics       | 35 MB |
| work_topics_pkey  | work_topics  | 65 MB |
| works_pkey        | works        | 35 MB |

## Workload Summary

The questions for the 7 benchmark queries are:

- (Point lookup) Who is Kate N. Bishop4?
- (Point lookup) When was "Gazing rituals in body dysmorphic disorder18" published?
- (Range query) How many works were published in each of the last 6 months of 2025?
- (Range query) Which works-topic pairs have a topic score above 0.8?
- (Aggregation) How many works are categorized under each topic?
- (Aggregation) How many works are there of each type?
- (Join) Who is the corresponding author for each work?

These queries meet all the pattern requirements and fit the design scenario of a literature-mapping tool for students. Any such tool must surely support searches of works or authors by name, getting counts of works, either over a range or in a specific category, is common for showing the number of results in a search and showing the size of a category, filtering by topic score allows students to find highly relevant works, and the works-authorships join is required for anything involving both a work and its authors, for example, when finding the corresponding author to reach out to with questions about the work.

## Initial Measurements

| Query                          | Plan                                                                                        | Bottleneck                                                                                                                                                        | Cold Time | Median Warm Time |
| ------------------------------ | ------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------- | ---------------- |
| b01-lookup-author-by-id        | Index Scan using authors_pkey                                                               | The Index Scan, since there are no other steps to the query.                                                                                                      | 0.12ms    | 0.05ms           |
| b02-lookup-work-by-title       | Seq Scan                                                                                    | The Seq Scan, since there are no other steps to the query.                                                                                                        | 307.41ms  | 255.16ms         |
| b03-range-works-by-year        | Seq Scan followed by a HashAggregate and then a Sort                                        | The Seq Scan, which took ~193/201 of the total time.                                                                                                              | 252.92ms  | 221.85ms         |
| b04-range-work_topics-by-score | Seq Scan followed by a Sort                                                                 | The Sort, which spilled to disk and took ~200/388 of the total time. This is only slightly more time than the Seq Scan though, so both steps were similarly slow. | 312.21ms  | 428.23ms         |
| b05-agg-work_topics-by-topic   | a Seq Scan followed by a Sort, then a GroupAggregate, and then another Sort                 | The first Sort, which spilled to disk and took ~647/1174 of the total time.                                                                                       | 1421.18ms | 1208.81ms        |
| b06-agg-works-by-type          | Seq Scan followed by a HashAggregate and then a Sort                                        | The HashAggregate, which took ~132/240 of the total time. The Seq Scan accounts for basically the rest of the time, at ~108/240.                                  | 241.05ms  | 239.92ms         |
| b07-join-works-authorships     | Seq Scan on `works` followed by a Hash and a SeqScan on `authorships`, and then a Hash Join | The Hash, which took 32 batches and ~282/738 of the total time. The next-longest step was the Hash Join, which took ~193/738 of the total time.                   | 1061.65ms | 753.45ms         |

## Hypotheses and Interventions

### b01-lookup-author-by-id

### b02-lookup-work-by-title

### b03-range-works-by-year

### b04-range-work_topics-by-score

### b05-agg-work_topics-by-topic

### b06-agg-works-by-type

### b07-join-works-authorships

## Final Measurements

## What I Would Do Differently
