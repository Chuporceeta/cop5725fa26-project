# COP5725 Fall 26 Project

### Xabier Sienra, B.S. in Computer Science

## Final Project: PsychDash

PsychDash is an interactive dashboard that provides information about scholarly works in Psychology. The dashboard features an overview of all the data in the database, views to lookup individual works, authors, and research topics, and a recommendation page that finds works with high relevance to two given topics.

To create and populate the database and launch the dashboard, run

```
uv run --env-file .env final/ARTIFACT/launch.py
```

For further details, see [final/README.md](final/README.md).

## Data

My dataset family is OpenAlex, and I selected works in Psychology as my slice.

Given that the data in OpenAlex is essentially all metadata relating to various research papers and articles, the field I selected didn't seem to be of great importance regarding what data would be available and what I could do with it. So, I just I chose Psychology because it is a field that interests me without being one of my fields of study (so I get some variety).

Since the available information about the published works includes details like citations and citation counts, reference counts, authors, related institutions, etc., I could use this data to answer questions about a given paper's impact or how similar papers relate across various statistics. Alternatively, I could instead analyze authors or institutions, investigating things like publication frequency or how similar papers from the same author or institution are.

### Scenario

You are building a literature-mapping tool for new graduate students. It needs works, authors, and the citation links between them to suggest what to read next.

### Schema

My database consists of 12 tables, representing 6 entities and 6 many-to-many relationships. The entity tables are `works`, `authors`, `sources`, `institutions`, `funders`, and `topics`, and each of the relationships tables, `citations`, `authorships`, `locations`, `affiliations`, `funding`, and `work_topics`, is a relation between `works` and another entity (including `works` itself). There are no other relationships in the database.

### Data subset

Since there are over 7 million works in Psychology available on OpenAlex, and the API only allows for 1000 requests per day, with each request only returning at most 200 results, I use a subset of the data slice. Namely, a seeded sample of 800 works in Psychology published in 2025 plus up to the first 200 works they each reference is used to fill `works`. The other entity tables are all filled from their relationships to the pulled works (e.g. `authors` contains only those authors who wrote one of the pulled works, `institutions` contains only those institutions which are affiliated with one of the pulled works, etc.). This yields a total 12648 works, 40052 authors, 7627 institutions, 4727 sources, 2029 topics, and 2523 funders, plus the numerous relationships between them.

Update 12/7: The same sample + referenced works now yields 16490 works, 49399 authors, 7407 institutions, 6459 sources, 1833 topics, and 2922 funders. The seed for the sample remains the same, so the changes must come from OpenAlex changing/updating their data in some way.

### Loading data

Running `uv run --env-file .env load.py` automatically pulls the data from the OpenAlex API, stores it as 12 separate csv files in `data/raw`, saves the 1000-row samples in `data/samples` and then copies that data into the PostgreSQL database. Note that the raw csv files do not necessarily follow the schema. In particular, duplicate PKs may be present, which are resolved when uploading to the database by ignoring conflicting rows (`INSERT ... ON CONFLICT DO NOTHING`).

### Data caveats

As already mentioned, the data features some duplicate keys. Some of these are introduced when fetching the data from the API, but others are naturally present. For example, a work may list the same author twice under a slight name variation. Other caveats present in the data include works citing themselves, authors lacking IDs, and invalid IDs (a work references another work which does not exist in the API). In general, these issues are resolved by not storing the offending row.

## Installation / Setup

To install `uv` on Windows, run

```
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

in Powershell. Then, in the project directory, run `uv sync` to setup the environment.

### Running Basic Queries

To run one of the queries, first run `set -a; source .env; set +a` to define `$DATABASE_URL`, and then run `psql "$DATABASE_URL" -f queries/q01.sql`, changing the filename to the desired query. On Windows, add DATABASE_URL to the environment variables, then run `psql "$env:DATABASE_URL" -f queries/q01.sql`

## Parquet vs CSV

Parquet is a column-oriented data file format. Data stored in a Parquet file is compressed column-wise, allowing for different encoding and compression schemes to be used for columns storing different data types. This allows Parquet to store data much more efficiently than CSV, which just stores everything as text. Additionally, column-wise organization allows for optimizing queries that only require specific columns instead of entire rows. In general Parquet is better for larger databases where storage space and query speed are important, whereas CSV remains useful for smaller databases where the performance gains are less meaningful and the human-readable format is preferable.

## Project 2 Analytics

The analytics queries primarily focus on identifying the most important or relevant works for some given criteria, as well as identifying patterns in publication output. Together, they use all entities and relationships except for funders and funding, with a large emphasis on works and topics.

An individual query can be run in the same way as described above. To run all the queries, run the following from the project directory:

```
uv run --env-file .env analytics/run_queries.py
```

Full query details are available in [analytics/README.md](analytics/README.md).

## Project 3 Tuning

The size of the tables in the database were too small for an index to be meaningful (tables ranged from ~2,000 to ~50,000 rows), so they were artificially scaled up to `MAX_ROWS=500000` (or slightly below it). All relationship tables were scaled up to exactly 500,000 rows, and the entity tables are similarly sized, with the two smallest being `authors` at 485,400 rows and `works` at 487,660 rows.

To run the before and after benchmarks on a fresh database, run the following commands (on Linux):

```
cp .env.example .env            # then edit DATABASE_URL
uv sync
uv run --env-file .env load.py  # Project 1 loader, into an empty database
uv run --env-file .env bench/benchmark.py before
set -a; source .env; set +a
psql "$DATABASE_URL" -f schema-changes.sql
uv run --env-file .env bench/benchmark.py after
```

The top three query improvements, based on the percent change in the median warm time are:

1. b01-lookup-author-by-name: 191.39ms to 0.05ms (99.97% decrease) after a btree index
2. b02-lookup-work-by-title: 231.28ms to 0.06ms (99.97% decrease) after a btree index
3. b03-range-works-by-year: 259.19ms to 17.77ms (93.14% decrease) after a btree index

Full details are available in [tuning.md](tuning.md).
