# COP5725 Fall 26 Project

### Xabier Sienra, B.S. in Computer Science

## Data

My dataset family is OpenAlex, and I selected works in Psychology as my slice.

Given that the data in OpenAlex is essentially all metadata relating to various research papers and articles, the field I selected didn't seem to be of great importance regarding what data would be available and what I could do with it. So, I just I chose Psychology because it is a field that interests me without being one of my fields of study (so I get some variety).

Since the available information about the published works includes details like citations and citation counts, reference counts, authors, related institutions, etc., I could use this data to answer questions about a given paper's impact or how similar papers relate across various statistics. Alternatively, I could instead analyze authors or institutions, investigating things like publication frequency or how similar papers from the same author or institution are.

## Installation / Setup

To install `uv` on Windows, run

```
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

in Powershell. Then, in the project directory, run the following to setup the environment:

```
uv init
uv add duckdb pandas
uv add --optional postgres "psycopg[binary]"
uv sync
```

## Parquet vs CSV

Parquet is a column-oriented data file format. Data stored in a Parquet file is compressed column-wise, allowing for different encoding and compression schemes to be used for columns storing different data types. This allows Parquet to store data much more efficiently than CSV, which just stores everything as text. Additionally, column-wise organization allows for optimizing queries that only require specific columns instead of entire rows. In general Parquet is better for larger databases where storage space and query speed are important, whereas CSV remains useful for smaller databases where the performance gains are less meaningful and the human-readable format is preferable.
