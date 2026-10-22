-- a08-deduplication.sql
-- Question: For each work, which of the available locations is the best one to access it?
-- Technique: row_number() = 1 pattern
-- Project 2 requirement: deduplication by key


SELECT w.title, s.name, is_published, is_oa
FROM (
    SELECT *, row_number() OVER (PARTITION BY work_id ORDER BY is_published DESC, is_oa DESC, source_id) as rk
    FROM locations
) r
JOIN works w ON work_id = w.id
JOIN sources s ON source_id = s.id
WHERE rk = 1
ORDER BY w.title