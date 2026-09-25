-- q02.sql
-- Question: How many works are associated with each topic?
-- Difficulty: easy

SELECT t.id, t.name, COUNT(*) AS num_works
FROM work_topics wt
JOIN topics t ON wt.topic_id = t.id
GROUP BY t.id
ORDER BY num_works DESC;
