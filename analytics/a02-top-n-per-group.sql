-- a02-top-n-per-group.sql
-- Question: Which 3 authors have the most citations in each topic?
-- Technique: rank() with PARTITION_BY
-- Project 2 requirement: top-N per group

WITH counts AS (
	SELECT wt.topic_id, a.author_id, count(*) as num_citations
	FROM citations c
	JOIN work_topics wt ON wt.work_id = c.reference_id
	JOIN authorships a ON wt.work_id = a.work_id
	GROUP BY (wt.topic_id, a.author_id)
), ranks AS (
	SELECT topic_id, author_id, num_citations,
		row_number() OVER (PARTITION BY topic_id ORDER BY num_citations DESC NULLS LAST) as rk
	FROM counts
)
SELECT t.name as topic_name, a.name as author_name, num_citations
FROM ranks r
JOIN authors a ON r.author_id = a.id
JOIN topics t ON r.topic_id = t.id
WHERE r.rk <= 3
ORDER BY topic_name, num_citations DESC
