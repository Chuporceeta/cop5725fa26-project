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
| affiliations | 500000 rows, 106 MB | 2026-11-12 01:23:17.112118+00 |
| authors      | 485400 rows, 74 MB  | 2026-11-12 01:23:16.305764+00 |
| authorships  | 500000 rows, 111 MB | 2026-11-12 01:23:16.668186+00 |
| citations    | 500000 rows, 109 MB | 2026-11-12 01:23:18.020398+00 |
| funders      | 498060 rows, 89 MB  | 2026-11-12 01:23:18.393596+00 |
| funding      | 500000 rows, 116 MB | 2026-11-12 01:23:18.547516+00 |
| institutions | 493650 rows, 89 MB  | 2026-11-12 01:23:16.964534+00 |
| locations    | 500000 rows, 106 MB | 2026-11-12 01:23:17.54313+00  |
| sources      | 496512 rows, 94 MB  | 2026-11-12 01:23:17.380415+00 |
| topics       | 499647 rows, 96 MB  | 2026-11-12 01:23:17.708551+00 |
| work_topics  | 500000 rows, 113 MB | 2026-11-12 01:23:17.869024+00 |
| works        | 487660 rows, 118 MB | 2026-11-12 01:23:18.23571+00  |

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

These queries meet all the pattern requirements and fit the design scenario of a literature-mapping tool for students. Any such tool must surely support searches of works or authors by name; getting counts of works, either over a range or in a specific category, is common for showing the number of results in a search and showing the size of a category; filtering by topic score allows students to find highly relevant works; and, the works-authorships join is required for anything involving both a work and its authors, for example, when finding the corresponding author to reach out to with questions about the work.

## Initial Measurements

| Query                          | Plan                                                                                        | Bottleneck                                                                                                     | Cold Time | Median Warm Time |
| ------------------------------ | ------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------- | --------- | ---------------- |
| b01-lookup-author-by-name      | Seq Scan                                                                                    | The Seq Scan, since there are no other steps to the plan.                                                      | 192.59ms  | 191.39ms         |
| b02-lookup-work-by-title       | Seq Scan                                                                                    | The Seq Scan, since there are no other steps to the plan.                                                      | 277.3ms   | 231.28ms         |
| b03-range-works-by-year        | Seq Scan followed by a HashAggregate and then a Sort                                        | The Seq Scan, which took ~232/243ms.                                                                           | 316.18ms  | 259.19ms         |
| b04-range-work_topics-by-score | Seq Scan followed by a Sort                                                                 | The Sort spilled to disk but is only 5ms slower than the Seq Scan, so both steps are slow.                     | 329.69ms  | 269.86ms         |
| b05-agg-work_topics-by-topic   | Seq Scan followed by a Sort, then a GroupAggregate, and then another Sort                   | The first Sort, which spilled to disk and took ~651/1182ms.                                                    | 1232.76ms | 1214.97ms        |
| b06-agg-works-by-type          | Seq Scan followed by a HashAggregate and then a Sort                                        | The HashAggregate, which took ~133/241ms. The Seq Scan accounts for basically the rest of the time, at ~108ms. | 242ms     | 241.55ms         |
| b07-join-works-authorships     | Seq Scan on `works` followed by a Hash and a SeqScan on `authorships`, and then a Hash Join | The Hash, which took 32 batches and ~288/730ms. The next-longest step was the Hash Join, which took ~188ms.    | 803.33ms  | 897.87ms         |

## Hypotheses and Interventions

\*Note: The setup of this project does not allow for changing `work_mem` for one query without that change also affecting all the other queries (doing so would require making the change inside the query file, but then the before/after benchmark won't work), so any potential improvements using `work_mem` mentioned here are ommitted in the actual changes. Changing `random_page_cost` faces this same issue, but it doesn't slow down any of my queries, so that change is allowed.

### b01-lookup-author-by-name

The bottleneck was the Seq Scan, so I created a btree index on `author.name`. This changed the Seq Scan to an Index Scan, which significantly improved the timing.

### b02-lookup-work-by-title

The bottleneck was the Seq Scan, so I created a btree index on `works.title`. This changed the Seq Scan to an Index Scan, which significantly improved the timing.

### b03-range-works-by-year

The bottleneck was the Seq Scan, so I created a btree index on `works.publication_date`. This changed the Seq Scan to a Bitmap Index Scan followed by a Bitmap Heap Scan, which significantly improved the timing. I attempted using a BRIN index after CLUSTERing `works` using the btree index, since theoretically `works` should be append-only, with works being added in order of publication. Unfortunately, this did not perform as well as the simple btree index.

### b04-range-work_topics-by-score

The bottleneck was the Sort, though the Seq Scan was similarly slow. I created a btree index on `work_topics.score` to change the Seq Scan to a Bitmap Index Scan and Bitmap Heap Scan, which meaningfully improved the timing but remained slow due to the Sort. Increasing `work_mem` would allow the Sort to not spill to disk so much (or at all), improving the timing. Alternatively, if random reads are fast enough (and the random page cost is lowered accordingly), PostgreSQL finds that just using an Index Scan yields even greater speedup.

### b05-agg-work_topics-by-topic

The bottleneck was the first Sort. Creating a btree index on `work_topics.topic` changed the Seq Scan and Sort to an Index Only Scan. This improved the time significantly, but the query remains somewhat slow due to the second Sort (the only one now), since it spills to disk. Notably, the Index Only Scan was initially still fetching everything from the heap, so the speedup was much smaller; running VACUUM helped PostgreSQL use the index properly, causing heap fetches to go to 0 and providing a much better timing improvement. Increasing `work_mem` to speed up the Sort ends up slowing down the whole query, since the planner switches back to the old plan, instead of using the index.

### b06-agg-works-by-type

The bottleneck was the HashAggregate, though the Seq Scan was similarly slow. Creating a btree index on `works.type` changed the Seq Scan and HashAggregate to an Index Only Scan and GroupAggregate, which halved the time needed. Notably, creating the index initially did nothing; similary to the previous query, running VACUUM after creating the index was necessary for the planner to realize it could do an Index Only Scan.

### b07-join-works-authorships

The bottleneck was the Hash, since it spilled to disk. Increasing `work_mem` to 128MB allows the Hash to run in a single batch without spilling to disk, though at a much higher memory cost. Interestingly, while this does speed up the Hash, it does not do so significantly (283ms -> 224ms); the Hash Join is also now able to run without spilling to disk at all, so it also sees some speedup - in fact, more than the Hash (193ms -> 95ms).

Creating a partial index on `authorships.work_id` and `authorships.author_id` where `authorships.is_corresponding` did nothing - the plan stayed the same. However, disabling Seq Scans to force the planner to use a Merge Join with an Index Only Scan on `authorships` and an Index Scan on `works` showed that this plan was in fact faster, but PostgreSQL estimated its cost to be higher than the other plan. Additionally creating a multicolumn index on `works.id` and `works.title` so as to be able to use two Index Only Scans sped it up even more, but cost estimate remained higher, so the planner continued to choose the same plan with Seq Scans and a Hash Join. Rather than permanently disabling Seq Scans, I found that lowering the random page cost from 4 to 3 (the same change as for b04) causes the estimated cost of the Merge Join plan to be lower and thus lets the planner choose that plan, providing significant speedup.

## Final Measurements

| Query                          | Plan                                                                 | Bottleneck                                                                                          | Cold Time                     | Median Warm Time             |
| ------------------------------ | -------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------- | ----------------------------- | ---------------------------- |
| b01-lookup-author-by-name      | Index Only Scan                                                      | The Index Only Scan, since there are no other steps to the plan.                                    | 192.59 → 0.19ms               | 191.39 → 0.05ms              |
| b02-lookup-work-by-title       | Index Scan                                                           | The Index Scan, since there are no other steps to the plan.                                         | 277.3 → 0.23ms                | 231.28 → 0.06ms              |
| b03-range-works-by-year        | Index Only Scan followed by HashAggregate and then Sort              | The Index Only Scan, which took ~11/18ms.                                                           | 316.18 → 19.57ms              | 259.19 → 17.77ms             |
| b04-range-work_topics-by-score | Index Scan                                                           | The Index Scan, since there are no other steps to the plan.                                         | 329.69 → 306.77ms             | 269.86 → 139.47ms            |
| b05-agg-work_topics-by-topic   | Index Only Scan followed by GroupAggregate and then Sort             | The Sort, since it spills to disk and takes ~259/513ms.                                             | 1232.76&nbsp;→&nbsp;1085.79ms | 1214.97&nbsp;→&nbsp;539.94ms |
| b06-agg-works-by-type          | Index Only Scan followed by GroupAggregate and then Sort             | The GroupAggregate, which takes ~66/124ms, closely followed by the Index Only Scan at ~59ms.        | 242 → 134.53ms                | 241.55 → 117.24ms            |
| b07-join-works-authorships     | Index Only Scans on `authorships` and `works` followed by Merge Join | The Merge Join, which takes ~88/214ms, closely followed by the Index Only Scan on `works` at ~85ms. | 803.33 → 337.85ms             | 897.87 → 228.13ms            |

(times show before → after)

## What I Would Do Differently

The primary thing I would do differently on a larger database is specific to the aggregation queries. If these are queries that are being run often, which they likely would be in the scenario, it would be better to use a materialized view storing the aggregation results. A separate summary table that is automatically updated via triggers would likely be even better, provided updates aren't frequent enough to become an issue. This avoids the aggregation cost, and, when there are many groups, as in b05, avoids repeatedly having to sort large amounts of data. An alternate solution for just avoiding the sort spilling to disk would be to CLUSTER the table, so that results are already sorted. For `work_topics`, one would have to analyze the common queries on that table to see if CLUSTERing on `topic_id` might have a negative impact on other queries that focus on `work_id`. The CLUSTER would also have to be redone periodically. Additionally, on a larger database, it is possible that the attempted BRIN index for q03 outperforms the btree index, or that the smaller memory requirement for a BRIN index outweighs the slight performance drop. Finally, for an actual production database, the planner config should also be adjusted to properly reflect the hardware being used, as the default config may lead to the planner choosing suboptimal plans (as we saw with q04 and q07).
