# PsychDash Architecture

```mermaid
flowchart TD
    USER[User] --> LAUNCH[launch.py]

    LAUNCH -->|1. Load data| LOAD[load.py]
    LAUNCH -->|2. Apply P3 schema changes| CH[schema-changes.sql]
    LAUNCH -->|3. Launch dashboard| APP[app.py]

    LOAD <--> |a. Fetch data| OA[(OpenAlex / File)]
    LOAD --> |b. Apply P1 schema| SCHEMA[schema.sql]
    LOAD --> |c. Augment + Insert data| DB

    SCHEMA --> |Create tables| DB
    CH --> |Create indexes| DB[(PostgreSQL)]

    APP <-->|Query DB w/psycopg| DB

    APP --> |Query results| DASH[Streamlit dashboard]

    DASH --> USER
```

PsychDash has two primary components: the PostgreSQL database and the Streamlit application. The application communicates with the database using the psycopg library. Queries are sent to the database and their results are packaged into Streamlit elements to display on the dashboard. All logic relating to selecting and filtering data is handled within the SQL queries, rather than inside the Python application.

The launch script runs in three main phases: first, the database is created and loaded with the data, then the schema changes from Project 3 are applied to create the indexes, and finally the dashboard itself is launched with Streamlit. The load script itself also has three phases: first the data is read from the raw file (or fetched from OpenAlex using their public API), then the schema from Project 1 is applied to the database to create the tables, and finally the data is inserted into the database and augmented to meet the predefined row cap.

## What did not work

Certain displays had to be changed for performance reasons. A list of all works available in the database, for example, is too large to simply display or let the user select a work from without causing severe lag and memory consumption, so certain queries had to be limited to only their first 500 results and others had filters added to control the number of results. A page for exploring chains of citations was considered but quickly abandoned, as the incompleteness of the available data makes it impossible to properly demo such a feature. Data augmentation was also disabled by default for faster load times.

## What I would change with another month

I would first resolve the performance issue mentioned above by adding pagination, allowing the full set of results to be viewed in chunks instead of only showing the first chunk. I would also seek to improve the data fetching and augmentation process to yield more interesting and usable data, primarily by having more complete citation chains. I would also add robust error handling to prevent failed queries from causing exposed error messages and a broken dashboard. Optimizations like additional indexes would also be considered for those queries that do not benefit from the Project 3 tuning.
