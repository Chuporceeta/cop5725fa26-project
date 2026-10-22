-- a10-additional.sql
-- Question: For each year, which work was cited the most by works published that year in each subfield? (tiebreak w/total reference count)
-- Technique: CTEs and RANK with PARTITION BY

WITH yr_sf_cited_counts AS (
    SELECT EXTRACT(YEAR FROM w.publication_date) AS year, t.subfield, c.reference_id, COUNT(DISTINCT w.id) AS cnt
    FROM citations c
    JOIN works AS w ON w.id = c.work_id
    JOIN work_topics wt ON wt.work_id = w.id
    JOIN topics t ON t.id = wt.topic_id
    WHERE w.publication_date IS NOT NULL
    GROUP BY year, t.subfield, c.reference_id
), cited_counts AS (
    SELECT w.id, COUNT(DISTINCT c.work_id) AS cnt
    FROM works w
    JOIN citations c on w.id = c.reference_id
    GROUP BY w.id
), ranks AS (
    SELECT a.year, a.subfield, a.reference_id, a.cnt, RANK() OVER (PARTITION BY year, subfield ORDER BY a.cnt DESC, b.cnt DESC) AS rnk
    FROM yr_sf_cited_counts a
    JOIN cited_counts b ON a.reference_id = b.id
)
SELECT year, subfield, w.title, cnt
FROM ranks r
JOIN works w ON r.reference_id = w.id
WHERE rnk = 1
ORDER BY subfield, year, title
