-- b06-agg-works-by-type.sql
-- Question: How many works are there of each type?
-- Pattern: aggregation over works.type

SELECT type, count(*)
FROM works
GROUP BY type
ORDER BY count DESC;