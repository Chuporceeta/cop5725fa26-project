-- a01-running-totals.sql
-- Question: How has the number of published works accumulated year-over-year?
-- Technique: window aggregate with explicit frame
-- Project 2 requirement: running total

WITH counts AS (
	SELECT EXTRACT(YEAR FROM publication_date) as publication_year, count(*) as num_works
	FROM works
	GROUP BY publication_year
)
SELECT publication_year, num_works,
		SUM(num_works) OVER (ORDER BY publication_year ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) as running_total
	FROM counts