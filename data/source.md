# Data Source

The data is pulled from OpenAlex using its REST API. OpenAlex data is made available under a CC0 license (https://creativecommons.org/publicdomain/zero/1.0/). The data is updated and made available through the API continously as new works are published.

The selected slice is works in the field of Psychology. This slice is one table containing 7504650 rows and 49 columns, though only 8 columns are fetched.

The full data slice can be accessed via the following url:

https://api.openalex.org/works?filter=primary_topic.field.id:fields/32&per_page=200&page=1

To only return the columns of interest, use:

https://api.openalex.org/works?filter=primary_topic.field.id:fields/32&select=id,title,publication_year,cited_by_count,referenced_works_count,fwci,type,language&per_page=200&page=1

To access the full data, one request must be made for each page of results.

## Sample

The 1000-row sample found in `sample.csv` can be reconstructed with

```
uv run data/fetch_sample.csv
```

For this sample, only works in Psychology published in 2025 are pulled.
