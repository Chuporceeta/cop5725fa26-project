-- a07a-naive.sql
-- Question: What are the 3 most active topics in each subfield?
-- Technique: correlated subquery or self-join

WITH topic_counts AS (
    SELECT MAX(t.name) AS name, MAX(t.subfield) AS subfield, count(*) AS cnt
    FROM work_topics wt
    JOIN topics t ON wt.topic_id = t.id
    GROUP BY wt.topic_id
)
SELECT subfield, name, cnt
FROM topic_counts tc1
WHERE (
    SELECT COUNT(*)
    FROM topic_counts tc2
    WHERE tc1.subfield = tc2.subfield AND tc2.cnt > tc1.cnt
) < 3
ORDER BY subfield, cnt DESC, name