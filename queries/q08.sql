-- q08.sql
-- Question: For each topic, which work is the most cited by other works in that topic (and how many times is it cited)?
-- Difficulty: hard

WITH counts AS (
	SELECT t.id AS topic_id, t.name AS topic, w.id AS work_id, w.title AS work, COUNT(*) AS citation_count
	FROM topics t
	JOIN work_topics wt ON t.id = wt.topic_id
	JOIN works w ON w.id = wt.work_id
	JOIN citations c ON wt.work_id = c.reference_id
	JOIN work_topics wt2 ON wt2.work_id = c.work_id
	WHERE t.id = wt2.topic_id
	GROUP BY (t.id, w.id)
),

maxes AS (
	SELECT topic_id, MAX(citation_count) AS max_count
	FROM counts
	GROUP BY topic_id
)

SELECT c.topic_id, c.topic, c.work_id, c.work, c.citation_count
FROM counts c
JOIN maxes m ON c.topic_id = m.topic_id AND c.citation_count = m.max_count
ORDER BY c.citation_count DESC, c.topic ASC;