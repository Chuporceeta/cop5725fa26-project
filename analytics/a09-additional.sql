-- a09-additional.sql
-- Question: For each institution, how does it publication output each year compare to its historical average up to that point?
-- Technique: CTEs, window aggregate

WITH pub_counts AS (
	SELECT a.institution_id, EXTRACT(YEAR FROM publication_date) as year, COUNT(DISTINCT w.id) as cnt
	FROM affiliations a
	JOIN works w ON a.work_id = w.id
	GROUP BY a.institution_id, year
	ORDER BY institution_id, year
), avgs AS (
    SELECT institution_id, year, cnt, AVG(cnt) OVER (PARTITION BY institution_id ORDER BY year ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING)
    FROM pub_counts
)
SELECT i.name, a.year, a.cnt, a.avg AS hist_avg, 100*(a.cnt-a.avg)/a.avg AS p_change
FROM avgs a
JOIN institutions i ON a.institution_id = i.id
ORDER BY i.name, a.year