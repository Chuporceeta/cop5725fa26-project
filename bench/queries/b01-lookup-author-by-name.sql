-- b01-lookup-author-by-name.sql
-- Question: Who is Kate N. Bishop4?
-- Pattern: point lookup on authors.id

SELECT name
FROM authors
WHERE name = 'Kate N. Bishop4';
