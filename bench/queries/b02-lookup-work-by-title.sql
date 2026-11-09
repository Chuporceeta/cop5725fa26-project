-- b02-lookup-work-by-title.sql
-- Question: When was "Gazing rituals in body dysmorphic disorder18" published?
-- Pattern: point lookup on works.title

SELECT id, title, publication_date
FROM works
WHERE title = 'Gazing rituals in body dysmorphic disorder18';
