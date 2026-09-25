# Data Source

The data is pulled from OpenAlex using its REST API. OpenAlex data is made available under a CC0 license (https://creativecommons.org/publicdomain/zero/1.0/). The data is updated and made available through the API continously as new works are published.

The selected slice is works in the field of Psychology. This slice is a denormalized table containing 7504650 rows and 49 columns.

The full data slice can be accessed via the following url:

https://api.openalex.org/works?filter=primary_topic.field.id:fields/32&per_page=200&page=1

To access the full data, one request must be made for each page of results.

## Sample

The 1000-row sample found in `sample.csv` can be reconstructed with

```
uv run data/fetch_sample.csv
```

For this sample, only works in Psychology published in 2025 are pulled.

## Full Description

To stay within the limits of the API, I use only a subset of the slice. A seeded sample of 800 works in Psychology published in 2025 is fetched with the following url:

https://api.openalex.org/works?filter=primary_topic.field.id:fields/32,publication_year:2025&select=id,title,type,language,publication_date,authorships,locations,topics,funders&sample=800&seed=5725&per_page=200&page=%s

Where %s is replaced with a page number from 1 to 4.
Then, for each of those works, up to 200 referenced works are fetched with the following url:

https://api.openalex.org/works?filter=cited_by:%s&select=id,title,type,language,publication_date,authorships,locations,topics,funders&per_page=200

where %s is replaced with a work ID. This yields a total of 12648 works. These works are fetched as a denormalized table containing 9 columns: id, title, type, language, publication_date, authorships, locations, topics, and funders.

The id, title, type, language, and publication_date columns compose the `works` table.

The `citations` table is populated with the second query. Each time the query is run, up to 200 rows are added, each containing the id of the referencing work (the one replacing the %s) and the id of a referenced work (one of the works returned by the query).

The remaining 4 columns — authorships, locations, topics, and funders — are lists containing relationships and nested entities. These are used to populate the remaining 10 tables, so the other entity tables only contain records with a relationship to one of the fetched works. Attempting to fetch the data in another manner would produce a database with very few related records.

The `authors` and `authorships` tables are extracted from the authorships column, where `authorships` stores the work-author relationships and `authors` stores the nested author information. Likewise with `sources` and `locations` from the locations column, `topics` and `work_topics` from the topics column, and `funders` and `funding` form the funders column.

`institutions` and `affiliations` are also extracted from the authorships column, which additionally stores the authors' institutional affiliations for that particular work. These affiliations are abstracted to affiliate the work with the institutions, rather than the authors, who may have many different affiliations across different works at different times.
