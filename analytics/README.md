Note: the analytics questions and purposes are written as if all the data were available. Because of the API limitations, this is not the case, so the results are interpreted in the context of how the data was fetched.

## a01: running totals

- Question: How has the number of published works accumulated year-over-year?
- Purpose: Shows how the field has grown/shrunk over the years (how many works are "old", is the field getting washed out with lots of new works or is it dying).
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

## a02: top 3 per group

- Question: Which 3 authors have the most citations in each topic? (citation in a topic means the cited work is in that topic)
- Purpose: Identifies influential authors in each research topic (who should you look into to get started in a topic).
- Technique: row_number() with PARTITION_BY
- Sample result:

| topic_name                   | author_name                     | num_citations |
| ---------------------------- | ------------------------------- | ------------- |
| AI and Big Data Applications | Luis Napoleón Quintanilla López | 1             |
| AI and Big Data Applications | Nayibe Soraya Sánchez León      | 1             |
| AI and Big Data Applications | Yonathan Mario Gonzáles Ttito   | 1             |
| AI and HR Technologies       | Yariv Itzkovich                 | 1             |
| AI and HR Technologies       | Artem Barger                    | 1             |

- Interesting result: Many topics do not have an author with more than 1 citation, likely due to the sparse data. The topics with authors that have many (> ~10) citations tend to be under Psychology, which makes sense given the slice and how the data was fetched.

## a03: period-over-period

- Question: How did the average number of authors per work change each year, compared to the previous year?
- Purpose: Identifies the prevalence and stability of collaboration (is there a tendency towards big works with lots of authors or small works by individuals).
- Technique: lag()
- Sample result:

| year | avg_cnt | yearly_change |
| ---- | ------- | ------------- |
| 1923 | 1       | \<null>       |
| 1924 | 0       | -1            |
| 1925 | 0       | 0             |
| 1926 | 0       | 0             |
| 1927 | 0       | 0             |

- Interesting result: The early years don't say much due to the data sparsity. We see a gradual trend of an increasing number of authors over the years, but the change from one year to the next still is negative fairly often despite the increasing trend. In particular, the average dropped by 0.6 authors from 2023 to 2024.
