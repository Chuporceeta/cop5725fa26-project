# Video Script

## Scenario (0:00)

My dataset is OpenAlex, which contains data about scholarly works and is made available through a REST API under a Creative Commons 0 license. My slice is works in Psychology, from which I fetched a sample of 800 works plus the works they cite. This yields a total of 12 tables, ranging from 2,922 rows for the funders table to 63,013 rows for the authorships table. The scenario for the data is a literature-mapping tool to be used by to provide recommendations to graduate students of what to read.

## Project 1: schema and loading (0:54)

Here in the diagram we can see that there are 6 entity tables: works, authors, topics, funders, institutions, and sources, and 6 relationship tables that associate each of these entities with their related work, including a works to works relationship for citations. All tables are in 3rd normal form to avoid redundancy and keep each relationship and entity distinct. The entity tables have unique ids as their primary keys, and the relationship tables use joint foreign keys. Query 5 asks for each work, which referenced works have the same funders, and who those funders are. We can see that there are only 735 returned rows, which is not a lot relative to the total number of works in the data, but interestingly we see that many of these rows feature the same works, indicating that funded works will often cite many other works that were funded by the same funder.

## Project 2: advanced SQL (2:37)

a03-period-over-period asks how the average number of authors per work changes year-to-year. This lets a user identify trends in collaboration in the field, such as a tendency towards big works with lots of authors versus small works by individuals. We can see that over time, the average number of authors has increased, particularly from 2000 onwards, though there is a sharp drop from 2023 to 2025.

a06-cte-pipeline asks, for any pair of topics, what are relevant works with a high number of citations and authors. This lets a user find works to read with high relevance and importance across multiple topics.

## Project 3: indexing and plans (4:16)

The slowest query was b05-agg-work_topics-by-topic, which counts how many works are categorized under each topic and had a median warm time of about 1.2 seconds. The initial plan was a Seq Scan followed by a Sort, then a GroupAggregate, and then another Sort. Adding a btree index to work_topics.topic_id let the planner change to a Index Only Scan in place of the Seq Scan and Sort, bringing the time down to just over half a second. The final Sort remains a bottleneck.

## The artifact (5:11)

The dashboard opens on the overview page, which shows us the number of rows in each of the entity tables, along with these two graphs. The first graph uses the results from the a01-running-totals query from Project 2, and shows the cumulative and individual number of works published each year. The second graph is froom the period-over-period query mentioned before, and shows the change in the number of authors per work.

Moving to the library of works, we get a view of the works table and can filter by the type of work, language, and publication year, and can also search by the title of the work. We then drilldown into any of those works and see all of its related entities: authors, topics, references, and so on.

Next is the list of research topics, which is very similar. We have a view of the topics table, including the number of works in each topic, using that same aggregation query with the index from Project 3 mentioned earlier. We can filter by subfield, and then drilldown into a specific topic and see all the works in the topic, ordered by their number of citations by other works in that topic, which is also a query from Project 1.

After that is the Author Explorer, which has a view of the authors table with the number of publications for each, and lets us filter by number of publications or search by name, and then select a single author to see their publication, collaboration, and research history, alongside some metrics.

## Limits and next steps (7:54)

The main thing that remains weak is the available data, which is just very limited and sparsely connected due to having to pull it from the OpenAlex API. Besides that, since its technically a simple fix, performance issues remain when dealing with large amounts of data. As mentioned before with Project 3, some queries got a large speedup but are still somewhat slow, and on the dashboard, the number of rows had to be limited to prevent the lag and memory consumption that comes with trying to display too many rows. With more time, I'd spend more time doing database optimizations like in Project 3, and I'd add pagination to the dashboard to be able to see all the data.
