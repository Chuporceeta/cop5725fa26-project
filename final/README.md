# PsychDash

## What the artifact does

PsychDash is an interactive dashboard that provides information about scholarly works in Psychology. The dashboard features an overview of all the data in the database, views to lookup individual works, authors, and research topics, and a recommendation page that finds works with high relevance to two given topics.

The dashboard is built in Python, using the Streamlit library to create the dashboard interface and Psycopg to connect to the database.

## How to install it

Python 3, uv, and PostgreSQL are required. Then simply run `uv sync` in the project root directory to automatically install all required dependencies. In particular, the libraries the dashboard uses are psycopg, pandas, streamlit, and altair (comes with streamlit). A proper dependencies list can be found in [pyproject.toml](../pyproject.toml).

Additionally, a .env file is required in the project root containing the PostgreSQL connection url and the max number of rows to load into the tables, as in [.env.example](../.env.example).

## How to run it

To create and populate the database and launch the dashboard, run `uv run --env-file .env final/ARTIFACT/launch.py`. By default, the launch script will read the data from `data/raw`. To fetch and augment the data from OpenAlex, add the `--fetch_data` flag at the end.

To just launch the dashboard, run `uv run --env-file .env streamlit run final/ARTIFACT/app.py`.

## How to test it

Simply running `launch.py` as above should be sufficient. If an error occurs in the loading process, ensure that the database is running and connected and test with `psql "$DATABASE_URL" -c "SELECT 1"`. If the database loads but the dashboard fails to launch, ensure all dependencies are properly installed with `uv sync`.

To demo the main dashboard features, ensure the following for each page:

1. Overview: ensure that the total numbers of works, authors, research topics, institutions, and funders are displayed at the top, followed by the graphs of publications and authorship by year.

2. Library of Works: apply a filter on type, language, or publication year, and try searching by title. Then select a work to explore and ensure its details are displayed.

3. Research Topics: filter by subfield, select a topic, and inspect the works and their citation counts.

4. List of Authors: search for an author by name, select one, and inspect their stats and history.

5. Reading Recommendations: select two subfields and a topic within each, then load recommendations. Results for highly related topics can benefit from adjusting the score percentile.

## How to extend it

The entire dashboard application lives in `final/ARTIFACT/app.py`.

At the top are functions for interacting with the database and loading data. These shouldn't need to be touched. Use them when fetching data for a table or chart.

The file entrypoint begins by defining the basic page setup, including the title, layout, and sidebar options. To add a new page to the dashboard, it needs to be added to the sidebar first.

Next come the definitions for each page, contained by if statements. To alter an existing page, find its if statement and make the desired change. To add a new page, add another elif with the page title and work inside it.

Within a page, elements are created in the same top-to-bottom order they appear in on the dashboard. The general flow is to query the database, then pass the returned dataframe to a Streamlit element to display the data.

## Known Limitations

- In the Library of Works and Research Topics pages, the views are limited to only the first 500 rows for the sake of performance

- A general absence of error handling: there aren't many possible errors, but any sort of disconnect from the database will bring down the whole dashboard with an exposed error message

- Not all data displays will give meaningful information; the sparse and artificially augmented (if enabled) nature of the data often makes for poor query results

- The dashboard cannot run standalone, it requires all its dependencies and associated scripts
