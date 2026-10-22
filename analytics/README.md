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

## a04: cumulative distribution

- Question: Which works rank in the top 25% of topic-relevance scores for all of their >1 related topics?
- Purpose: Identifies works that are strongly associated in several research topics (what works are strongly cross-disciplinary).
- Technique: cume_dist()
- Sample result:

| id                               | title                                                                                                                                                                                   | min | max |
| -------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --- | --- |
| https://openalex.org/W4382865021 | Neurofeedback as neuroempowerment technique for affective regulation and interoceptive awareness in adolescence: preliminary considerations applied to a psychogenic pseudosyncope case | 1   | 1   |
| https://openalex.org/W3168701861 | "Digital health, big data and smart technologies for the care of patients with systemic autoimmune diseases: Where do we stand?"                                                        | 1   | 1   |
| https://openalex.org/W2807326971 | Partial least squares-discriminant analysis (PLS-DA) for classification of high-dimensional (HD) data: a review of contemporary practice strategies and knowledge gaps                  | 1   | 1   |
| https://openalex.org/W4200157762 | How does regulatory framework impact sectoral performance? A systematic literature review                                                                                               | 1   | 1   |
| https://openalex.org/W2045403074 | Phenomenology of Perception                                                                                                                                                             | 1   | 1   |

- Interesting result: Only 668 rows are returned of the total 12000+ works in the database, showing that this is a fairly strict requirement, especially when considering that the sparsity of data makes it such that some works have a low topic-relevance score that is still high in the distribution. A surprising number of works are at the top of the distribution in all their topics (93 total), but this is likely due to the aforementioned sparsity.

## a06: CTE pipeline

- Question: For any pair of topics, what are relevant works with a high number of citations and authors?
- Purpose: Identifies recommended papers to read for a student interested in the given topics.
- Technique: CTE pipeline
- Sample result:

| topic1                                             | topic2                                       | title                                                                                                                         | score1              | score2               | num_citations | num_authors |
| -------------------------------------------------- | -------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------- | ------------------- | -------------------- | ------------- | ----------- |
| Job Satisfaction and Organizational Behavior       | Innovation and Knowledge Management          | Effects of B2B partnerships on the role stressors and well-being of alliance officers: A multi-level investigation            | 0.9696999788284302  | 0.9595999717712402   | 1             | 3           |
| Corporate Finance and Governance                   | Job Satisfaction and Organizational Behavior | Does a Customer on the Board of Directors Affect Business-to-Business Firm Performance?                                       | 0.9994000196456909  | 0.9771999716758728   | 1             | 4           |
| EFL/ESL Teaching and Learning                      | Teacher Education and Leadership Studies     | Getting to the heart of the matter: Discursive negotiations of emotions within literacy coaching interactions                 | 0.9764999747276306  | 0.9682999849319458   | 1             | 1           |
| Schizophrenia research and treatment               | Dementia and Cognitive Impairment Research   | Neuroanatomical correlates and predictors of psychotic symptoms in Alzheimer's disease: A systematic review and meta-analysis | 0.0731000006198883  | 0.7853000164031982   | 1             | 5           |
| "Diabetes, Cardiovascular Risks, and Lipoproteins" | "Obesity, Physical Activity, Diet"           | "Depression and body mass index, a u-shaped association"                                                                      | 0.01549999974668026 | 0.016699999570846558 | 1             | 5           |

- Interesting result: Despite not limiting the number of works returned per topic pair, the similarity requirement is strict enough that most pairs yield only 1 work, if any. Additionally, topics pairs that overlap in one topic will occasionally yield the same work. Both of these results are likely impacted by the data sparsity. For use in an actual recommendation system, likely some sort of metric should be computed from the scores, number of citations, and number of authors to be able to give more weight to the latter two metrics in the ranking.

## a07: naive vs window comparison

- Question: What are the 3 topics with the most works in each subfield?
- Purpose: Identifies the most active research topics in each subfield (what are researchers in the subfield focused on).
- Techniques: correlated subquery and RANK() OVER (PARTITION ... ORDER BY ...)
- EXPLAIN ANALYZE results: naive has a cost of 96423 and an actual time of 1171ms, window has a cost of 1998 and an actual time of 102ms, showing that the window function is just over 10x faster than the naive solution.
- Sample result:

| subfield              | name                                               | cnt |
| --------------------- | -------------------------------------------------- | --- |
| Accounting            | Corporate Finance and Governance                   | 28  |
| Accounting            | "Financial Literacy, Pension, Retirement Analysis" | 17  |
| Accounting            | "Auditing, Earnings Management, Governance"        | 15  |
| Aerospace Engineering | Military Technology and Strategies                 | 3   |
| Aerospace Engineering | Robotics and Sensor-Based Localization             | 3   |

- Interesting result: Despite the slice being works in Psychology, a large number of subfields listed are clearly from other fields, meaning the Psychology works are citing works in other fields, which is expected but surprising when some of those other works are, for example, Architecture or Oceanography. Naturally, the subfields of Psychology have many more works listed under them, and some of these other subfields don't even have enough works to have 3 topics listed.

## a08: deduplication by key

- Question: For each work, which of the available locations is the best one to access it?
- Purpose: Gets a canonical preferred source to use for a reading list.
- Technique: row_number() = 1 pattern
- Sample result:

| title                                                                                                                                 | name                                               | is_published | is_oa |
| ------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------- | ------------ | ----- |
| """Gratitude Is With Me All the Time"": How Gratitude Relates to Wisdom"                                                              | The Journals of Gerontology Series B               | true         | true  |
| """O Soul, Come Back!"" A Study in The Changing Conceptions of The Soul and Afterlife in Pre-Buddhist China"                          | Harvard Journal of Asiatic Studies                 | true         | false |
| """The Holding Environment"" And The Therapeutic Action Of Psychoanalysis"                                                            | Journal of the American Psychoanalytic Association | true         | false |
| "#Sleepyteens: Social media use in adolescence is associated with poor sleep quality, anxiety, depression and low self‐esteem"        | Journal of Adolescence                             | true         | false |
| 'Bearly' Changing with the Seasons: Bears of Five Species Show Few Behavioral Changes Across Seasons and at Varying Visitor Densities | Animal Behavior and Cognition                      | true         | true  |

- Interesting result: Not all works are available with open access, which is fairly expected. However, there are also some works that aren't published anywhere, which is surprising since all works in the database are from 2025 or earlier. Additionally, some works' publication status is simply unknown (NULL), which is presumably a failing of the original data source (aka OpenAlex).

## a09: additional

- Question: For each institution, how does it publication output each year compare to its historical average up to that point?
- Purpose: Identifies periods of high or low institutional activity (when did this institution do most of its work, is it still doing research).
- Technique: CTEs, window aggregate
- Sample result:

| name                                         | year | cnt | hist_avg | p_change |
| -------------------------------------------- | ---- | --- | -------- | -------- |
| """Dunarea de Jos"" University of Galati"    | 2025 | 1   | \<null>  | \<null>  |
| 23andMe (United States)                      | 2016 | 1   | \<null>  | \<null>  |
| 3M (United States)                           | 2021 | 1   | \<null>  | \<null>  |
| 424 General Military Hospital                | 2023 | 1   | \<null>  | \<null>  |
| A\*STAR-NUS Clinical Imaging Research Centre | 2017 | 1   | \<null>  | \<null>  |

- Interesting result: Naturally, institutions with only one year of activity have no history to compare to. A surprising number fall into this category. The publication numbers are generally all very low, with occasional spikes. A more complete dataset would provide better, more meaningful results.

## a10: additional

- Question: For each year, which work was cited the most by works published that year in each subfield? (tiebreak w/total reference count)
- Purpose: Identifies the most important work each year for each subfield (what works have been most impactful).
- Technique: CTEs and RANK with PARTITION BY
- Sample result:

| year | subfield                   | title                                                                                                           | cnt |
| ---- | -------------------------- | --------------------------------------------------------------------------------------------------------------- | --- |
| 2025 | Animal Science and Zoology | Fitting Linear Mixed-Effects Models Using lme4                                                                  | 1   |
| 2025 | Applied Psychology         | "G\*Power 3: A flexible statistical power analysis program for the social, behavioral, and biomedical sciences" | 2   |
| 2025 | Applied Psychology         | The PHQ-9                                                                                                       | 2   |
| 2025 | Archeology                 | Tefsir Metodolojisinde Anlam-Yorum Ayrımının Temelleri                                                          | 1   |
| 2025 | Archeology                 | Türkiye'de İşârî Tefsir Üzerine Yayınlanan Akademik Çalışmaların Bibliyometrik Analizi (1925-2023)              | 1   |

- Interesting result: Since the data only contains works from 2025 and the works they reference, the query only yields results for 2025. Additionally, the citation counts are very small since, for a given work, most of the works that cite it are not included in the data. Naturally, the subfields in Psychology have works with higher counts than the others.
