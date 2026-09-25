-- q04.sql
-- Question: Which works are published with open access (and where)?
-- Difficulty: easy

SELECT w.id AS work_id, w.title AS work_title, s.id AS source_id, s.name AS source_name
FROM works w
JOIN locations l ON w.id = l.work_id
JOIN sources s ON s.id = l.source_id
WHERE l.is_oa IS TRUE AND l.is_published IS TRUE;
