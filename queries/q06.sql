-- q06.sql
-- Question: How often does each author reference one of their own works?
-- Difficulty: medium

SELECT a.id, a.name, COUNT(*) AS self_references
FROM authors a
JOIN authorships au1 ON a.id = au1.author_id
JOIN citations c ON au1.work_id = c.work_id
JOIN authorships au2 ON au2.work_id = c.reference_id
WHERE a.id = au2.author_id
GROUP BY a.id
ORDER BY self_references DESC;
