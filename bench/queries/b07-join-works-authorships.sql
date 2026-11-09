-- b07-join-works-authorships.sql
-- Question: Who is the corresponding author for each work?
-- Pattern: join on works.id = authorships.work_id

SELECT w.id, w.title, a.author_id
FROM works w
JOIN authorships a ON w.id = a.work_id
WHERE a.is_corresponding;