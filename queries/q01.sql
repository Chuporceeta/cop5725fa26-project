-- q01.sql
-- Question: Which works have never been referenced?
-- Difficulty: easy

SELECT w.id, w.title
FROM works w
LEFT JOIN citations c ON w.id = c.reference_id
WHERE c.work_id IS NULL;
