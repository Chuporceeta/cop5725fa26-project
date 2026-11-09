-- b01-lookup-author-by-id.sql
-- Question: Which author has id https://openalex.org/A51121292698?
-- Pattern: point lookup on authors.id

SELECT name
FROM authors
WHERE id = 'https://openalex.org/A51121292698';
