-- a07b-window.sql
-- Question: What are the 3 most active topics in each subfield?
-- Technique: window function

WITH topic_counts AS (
    SELECT MAX(t.name) AS name, MAX(t.subfield) AS subfield, count(*) AS cnt
    FROM work_topics wt
    JOIN topics t ON wt.topic_id = t.id
    GROUP BY wt.topic_id
), ranks AS (
    SELECT name, subfield, cnt, RANK() OVER (PARTITION BY subfield ORDER BY cnt DESC) AS rnk
    FROM topic_counts
)
SELECT subfield, name, cnt
FROM ranks
WHERE rnk <= 3
ORDER BY subfield, cnt DESC, name