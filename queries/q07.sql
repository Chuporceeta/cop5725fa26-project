-- q07.sql
-- Question: For each topic, which institution has the most works in that topic (and how many is that)?
-- Difficulty: hard

WITH counts AS (
	SELECT t.id AS topic_id, t.name AS topic, a.institution_id, COUNT(*) AS num_works
	FROM topics t
	JOIN work_topics wt ON t.id = wt.topic_id
	JOIN affiliations a ON a.work_id = wt.work_id
	GROUP BY (t.id, a.institution_id)
),

maxes AS (
	SELECT topic_id, MAX(num_works) AS max_num
	FROM counts
	GROUP BY topic_id
)

SELECT c.topic_id, c.topic, i.name AS institution, c.num_works
FROM counts c
JOIN maxes m ON c.topic_id = m.topic_id and c.num_works = m.max_num
JOIN institutions i ON c.institution_id = i.id
ORDER BY c.num_works DESC, c.topic ASC;