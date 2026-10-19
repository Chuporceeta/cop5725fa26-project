# Project 1 notes for Xabier Sienra

These notes list what worked, what cost points, tips that did not cost points, and what to do before Project 2 and 3.
Your loader takes about 206 seconds from an empty database once data/raw/ exists, prints counts for all 12 tables, and all 8 queries run and answer their questions.

## Score

| Area | Points | Out of | How the points were assigned |
|---|---|---|---|
| Schema design | 23 | 25 | Tables and normalization, including table comments 7/8; primary keys 4/4; foreign keys 5/5; constraints 4/4; data types 3/4 |
| ETL | 15 | 15 |  |
| Queries | 30 | 30 | q01 3, q02 3, q03 3, q04 3, q05 3, q06 3, q07 3, q08 3 (3 each); required query features 6/6 |
| Documentation | 9 | 10 | README 7/7; ER diagram 2/3 |
| Schema reviews | 8 | 10 | Diagram on main 3/3; reconstruction 1 2/3; reconstruction 2 3/3; assumption comments 0/1 |
| Review response | 4 | 5 | Discussion of the differences 1/2; categories 2/2; closing paragraph 1/1 |
| Repo hygiene | 4 | 5 |  |
| Total | 93 | 100 | |

## What worked well

- The schema has 12 tables with a composite primary key on every link table and foreign keys on every link column. `citations` points twice at `works` and has `CHECK (reference_id <> work_id)`, which removes self-citations before they reach a query.
- load.py applies schema.sql first (`conn.execute(schema)`, line 142), stages each table in a temp table, and inserts with `ON CONFLICT DO NOTHING` (lines 146-151). The log prints rows fetched and rows inserted for every table, so skipped duplicates are visible (affiliations shows 44,391 fetched and 20,993 inserted). A load on a clean database prints works 9,338, authors 28,460, authorships 34,913 and citations 8,694.
- Your queries are the strongest part. q01 uses `LEFT JOIN citations ... WHERE c.work_id IS NULL` as an anti-join. q07 and q08 combine a `counts` CTE with a `maxes` CTE and keep ties. q06 finds self-citation by joining `authorships` twice, which reads clearly.
- The README and data/source.md say why the data is a subset (the daily request limit), give the exact URLs, and list the data problems you drop (self-citations, authors without ids, dangling references).
- COLLABORATORS.md says that no classmates or AI tools were involved and lists each source with the task it helped with.
- Your reconstruction of diagram 18 follows the diagram closely, including the composite foreign key from `TitlePrincipalCharacter` to `TitlePrincipal`.
- The v1 tag exists, `.env` and data/raw/ are ignored, and no raw data is committed.

## What cost points

### Schema design (schema.sql)

The keys and foreign keys cover every relationship. Two items cost points, and both are design choices with small fixes.

- `affiliations(work_id, institution_id)` links works to institutions, so a query cannot say which author belongs to which institution. OpenAlex gives that inside each authorship (`authorship["institutions"]`), and load.py flattens it at lines 51-66. data/source.md (line 44) says authors have different affiliations on different works, which is the reason to key the affiliation on the authorship:

```sql
CREATE TABLE authorship_institutions (
    work_id        text NOT NULL,
    author_id      text NOT NULL,
    institution_id text NOT NULL REFERENCES institutions(id),
    PRIMARY KEY (work_id, author_id, institution_id),
    FOREIGN KEY (work_id, author_id) REFERENCES authorships(work_id, author_id)
);
```

In `process()`, move the institution loop inside the author loop (after the `authorships.append(...)` call) and add the author to each row:

```python
for institution in authorship["institutions"]:
    if institution["id"] not in institution_ids:
        institution_ids.add(institution["id"])
        institutions.append({"id": institution["id"], "name": institution["display_name"], "type": institution["type"]})
    affiliations.append({"work_id": work["id"], "author_id": author["id"], "institution_id": institution["id"]})
```

The institutions of authors without an id drop out, as those authors do. Several authors can list the same institution on one work, so q07 then needs `COUNT(DISTINCT wt.work_id)` in place of `COUNT(*)`.

- Every id stores the full URL (`https://openalex.org/W...`) as text. The numeric part exceeds 2,147,483,647 for 680 of the 1,000 works, all 1,000 authors and 342 of the 1,000 institutions in your committed samples (data/samples/works.csv, authors.csv and institutions.csv), which is the case the project page's types bullet describes with bigint. The long strings also repeat in every link table and in every index you build for Project 2. Store the numeric part as `bigint` and rebuild the URL with `'https://openalex.org/W' || id` where you need it:

```python
def oid(url):
    """Turns https://openalex.org/W4409980173 into 4409980173."""
    return int(url.rsplit("/", 1)[-1][1:])
```

### Documentation (er-diagram.png)

The final diagram shows 12 tables, key icons, and arrows labeled with the referencing column (`author_id:id`), and it matches schema.sql.
It draws no cardinality, so a reader cannot tell a one-to-many link from a many-to-many link, and the project page asks for cardinality on both ends of every relationship.
Add a 1 or N mark at each end of the arrows by hand, or redraw it in dbdiagram.io or a mermaid `erDiagram` block, which the project page accepts and which draw crow's-foot ends.

### Schema reviews

Neither 02.sql nor 18.sql opens with a comment block that lists the choices the diagram left open.
02.sql has 2 more defects.

- The diagram underlines only `movie_id` in `imdb_movie_nicknames` but draws the link with a crow's foot on the nicknames side. The file makes `movie_id` the whole primary key (line 25), which allows 1 nickname per movie. Where a diagram contradicts itself, choose the reading that keeps all the data (a composite key such as `(movie_id, title, region)` or a surrogate id) and record the choice in the comment block.
- The `DROP TABLE` list on line 1 names `nicknames` and lists `imdb_movie` twice, so a second run fails at `CREATE TABLE imdb_movie_nicknames` because the table still exists. Replace `nicknames` with `imdb_movie_nicknames`. The column is also spelled `titel` where the diagram says `title`.

A short block is the whole requirement:

```sql
-- Assumptions
-- 1. The diagram underlines only movie_id in imdb_movie_nicknames but draws many nicknames per movie.
--    I used (movie_id, title, region) as the key so that a movie can have several nicknames.
-- 2. The diagram does not mark NOT NULL, so every non-key column is nullable.
```

### Review response

schema.md covers both reconstructions and says who owns each difference. This area cost points because the discussion omits differences and one sentence does not match the files.

- Reconstruction A also makes `works.title`, `language`, `publication_date` and `institutions.type` NOT NULL (A.sql lines 41, 49, 51 and 52) and both `locations` flags NOT NULL (lines 100-101), where schema.sql allows NULL. The response does not list these differences, although "Other notes" says some columns became nullable after the diagram.
- You write that reviewer B put NOT NULL only on key columns "whereas I specified it on all of my table columns". B.sql does limit NOT NULL to key columns, but schema.sql leaves `works.title`, `language`, `publication_date`, `institutions.type` and both `locations` flags nullable, so the sentence does not describe schema.sql. B's header comment says the diagram does not show nullability. The diagram marks NOT NULL with a small circle on the column icon and has no legend, so this difference fits "diagram ambiguity" as well as "reviewer misread". Say which reading you intended and why the diagram allowed the other.

### Repo hygiene

The project arrives in a single commit with the message "Project 1".
Smaller commits (schema, loader, queries, documentation) let you see what changed and revert one piece.

## Tips that did not cost points

### The clean-clone crash and the download step

On a clean clone load.py stops with `OSError: Cannot save file into a non-existent directory: 'data/raw'`, raised by pandas at the first write (line 105).
data/raw is gitignored and no line creates it. This did not cost points.
Add `os.makedirs("data/raw", exist_ok=True)` at the top of `fetch_data()`.

Every run deletes data/raw/*.csv (lines 18-20) and downloads everything again, about 804 requests (4 pages plus 1 citation request per work).
Your README quotes 1,000 requests per day, so a second full download in one day exceeds that limit.
The re-download and the missing retry did not cost points.
The `--no_fetch` flag already exists but the README never mentions it, and it is the opposite of the safer default.
A marker file makes the download step skip itself when the data is complete, and a crash during a download leaves no marker, so the next run fetches again:

```python
DONE = "data/raw/.complete"
if "--refresh" in sys.argv or not os.path.exists(DONE):
    fetch_data()
    get_samples()
    open(DONE, "w").close()
```

Lines 89 and 95 call `urlopen` with no retry or timeout, so an HTTP 429 or 5xx ends the run with a traceback.
A helper with backoff protects the loader on a busy network:

```python
import time
import urllib.error


def get_json(url: str, attempts: int = 5) -> dict:
    """Fetches JSON from the OpenAlex API and retries on rate limits and server errors."""
    headers = {}
    if os.environ.get("OPENALEX_API_KEY"):
        headers["Authorization"] = f"Bearer {os.environ['OPENALEX_API_KEY']}"
    for attempt in range(attempts):
        try:
            request = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(request, timeout=60) as response:
                return json.load(response)
        except urllib.error.HTTPError as err:
            if err.code not in (429, 500, 502, 503) or attempt == attempts - 1:
                raise
            time.sleep(2**attempt)
```

Call it as `loaded = get_json(WORKS % i)` and `for reference in get_json(CITATIONS % work["id"][21:])["results"]:`.
OpenAlex issues a free API key (https://openalex.org/settings/api) that raises the daily request budget well above keyless calls.
The project page asks `.env.example` to list every variable the loader reads, so add `OPENALEX_API_KEY=` there with a comment that says where to get it.

### Slice size

`sample=800` is hard-coded in the URL (line 12) and `range(1, 5)` hard-codes the 4 pages (line 33).
The README documents the cut and the reason, so it cost nothing.
Projects 2 and 3 need the full slice, so move the size into a parameter, with the default easy to raise:

```python
SAMPLE_SIZE = int(os.environ.get("SAMPLE_SIZE", "800"))
PAGES = -(-SAMPLE_SIZE // 200)  # 200 results per page
...
f"&sample={SAMPLE_SIZE}&seed=5725&per_page=200&page=%s"
...
for i in range(1, PAGES + 1):
```

Record the value used for each load in the README, and list `SAMPLE_SIZE` in .env.example.
A small value such as 20 is useful while developing, but `get_samples()` calls `next(f)` 1001 times and raises `StopIteration` for a table with fewer rows. `itertools.islice(f, 1001)` handles that case, which is also what the project page means by "or the whole relation if it is smaller".

### Queries

- q01 can only see citations from the 800 sampled works (lines 95-98 record references only for those works), so "never referenced" means "not referenced by a loaded work". Say that in the header comment, so a reader does not take the list as a finding about all of OpenAlex.
- q08 reports 4, 3 and 3 citations in its first rows. Those counts reflect the small slice, so a comment saying that keeps a reader from reading them as a finding. A larger slice gives more spread.
- q05 returns one row per funder that both works list, so a pair of works appears twice when 2 funders match. A comment saying that makes the row count easier to interpret.
- q01 and q04 have no `ORDER BY`, so the first 100 rows saved in queries/results can change between runs. Add `ORDER BY w.id` to q01 and `ORDER BY w.id, s.id` to q04.
- q07 and q08 find the maximum with a second CTE. `RANK()` returns the same rows with one CTE less, and `rnk <= 3` would give the top 3 per topic. The window functions lectures cover top-N per group. On the committed samples this version returns the same 543 rows as your q07:

```sql
WITH counts AS (
    SELECT t.id AS topic_id, t.name AS topic, a.institution_id, COUNT(*) AS num_works
    FROM topics t
    JOIN work_topics wt ON t.id = wt.topic_id
    JOIN affiliations a ON a.work_id = wt.work_id
    GROUP BY t.id, t.name, a.institution_id
), ranked AS (
    SELECT topic_id, topic, institution_id, num_works,
           RANK() OVER (PARTITION BY topic_id ORDER BY num_works DESC) AS rnk
    FROM counts
)
SELECT r.topic_id, r.topic, i.name AS institution, r.num_works
FROM ranked r
JOIN institutions i ON i.id = r.institution_id
WHERE r.rnk = 1
ORDER BY r.num_works DESC, r.topic;
```

### Constraints

Constraints cost nothing, because schema.sql has NOT NULL on most columns and a CHECK on `citations`.
`author_position` accepts any string and `score` accepts any number.
Run `SELECT DISTINCT author_position FROM authorships;` and `SELECT min(score), max(score) FROM work_topics;`, and if the values are first, middle and last and fall between 0 and 1, add `CHECK (author_position IN ('first', 'middle', 'last'))` and `CHECK (score BETWEEN 0 AND 1)`.
The views, constraints and triggers lecture covers CHECK and where it stops (Textbook §7.1-7.2, p. 311).

### README setup

The README setup block lists `uv init` and `uv add optional postgres`, and neither cost points, because the load and query commands are in the README and `uv run --env-file .env load.py` syncs the environment itself.
`uv add optional postgres` adds 2 packages called optional and postgres, not the extra, and the extra is already in pyproject.toml.
A reader who clones the repository needs `uv sync` and a `.env` file, so a list that starts with those steps shows the whole path:

```
uv sync
cp .env.example .env     # then set DATABASE_URL in .env
set -a; source .env; set +a
uv run --env-file .env load.py
psql "$DATABASE_URL" -f queries/q01.sql
```

The uv install command is Windows-only, so add the macOS and Linux one-liner from the uv documentation.
Add the runtime as well. A full load takes about 206 seconds, and it makes about 800 API requests.
The README and data/source.md give 12,648 works and 40,052 authors, and a load gives 9,338 works and 28,460 authors, because the referenced works come from the live API. Record the fetch date next to the counts, or drop them.
The Parquet section from Project 0 can move into data/source.md or go.

### Schema.md labels

Labeling each difference with its category (diagram ambiguity, reviewer misread, flaw found) did not cost points, because each entry says who owns the difference.
Using the 3 names makes the response easier to check, and the closing paragraph can say what changed in the diagram as well as in schema.sql:

```
Difference: B made the non-key columns nullable.
Category: diagram ambiguity (the NOT NULL circle has no legend).
Change: I added a legend and NN marks to the diagram.
```

### Repository layout

reconstructER02.png, reconstructER18.png, 02.sql and 18.sql sit in the repository root. A reconstruction-review/ folder, as the project page describes, keeps the root clean. This cost nothing.

## Before Project 2 and 3

- Add indexes on the foreign key columns that your joins use and that no primary key leads with: `citations (reference_id)`, `authorships (author_id)`, `work_topics (topic_id)` and `affiliations (institution_id)`. An index is a separate, sorted structure that the database keeps up to date on every write (Textbook Ch. 14.1). Measure each query with `EXPLAIN (ANALYZE, BUFFERS)` before and after. The PostgreSQL index types lecture covers multi-column and partial indexes and why column order matters.
- Save the plans for q05 and q08 now as a baseline. q05 has six table references in its `FROM` clause and q08 joins `work_topics` twice. The join algorithms lectures explain the hash and nested-loop choices (Textbook §15.3.1, p. 719 for nested loops; §15.6.3, p. 742 for an index on the join key).
- Raise the data volume. About 9,000 works are small enough that most plans choose sequential scans, which hides the effect of indexes. A larger `SAMPLE_SIZE` with the cache above gives plans worth comparing, and a frozen data/raw lets your Project 2 before-and-after comparison use the same rows.
- Build a view for the join of works to authors and institutions that q05, q06 and q07 repeat (Textbook §8.1, p. 341).

## Next steps, ordered by value

1. Key the institution on the authorship in schema.sql and load.py, and update q07 to count distinct works.
2. Store the numeric part of each OpenAlex id as `bigint`.
3. Add cardinality marks to the diagram, and say which columns are NOT NULL in a legend.
4. Fix the nickname key and the `DROP` list in 02.sql, and open every reconstruction file with an assumptions block.
5. List the NOT NULL differences in reconstruction A in schema.md, and correct the sentence about B.
6. Commit by piece from now on.
7. Create data/raw in load.py, skip the download when the data is complete, and add retry with backoff and the optional API key.
8. Make the sample size a parameter and use `islice` in `get_samples()`.
9. Update the README setup steps and counts, and add header comments and `ORDER BY` to the queries that need them.
10. Add the CHECK constraints on `author_position` and `score` once a query confirms the values.
