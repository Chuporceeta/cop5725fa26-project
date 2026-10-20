Note: the analytics questions and purposes are written as if all the data were available. Because of the API limitations, this is not the case, so the results are interpreted in the context of how the data was fetched.

## a01: running totals

- Question: How has the number of published works accumulated year-over-year?
- Purpose: Shows how the field has grown/shrunk over the years.
- Technique: window aggregate with explicit frame
- Sample result:

| publication_year | num_works | running_total |
| ---------------- | --------- | ------------- |
| 1923             | 1         | 1             |
| 1928             | 1         | 2             |
| 1929             | 1         | 3             |
| 1931             | 2         | 5             |
| 1934             | 2         | 7             |

- Interesting result: The database only contains 87 works published in or before 1970, and 1,815 in or before 2005. Of the total 12,648 works, these are fairly small proportions, showing that most of the works in our data (i.e. the works referenced by our sample of 800 works from 2025) are from recent years, though there are still older works from even a century ago being referenced.
