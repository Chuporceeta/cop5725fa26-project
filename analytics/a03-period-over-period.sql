-- a03-period-over-period.sql
-- Question: How did the average number of authors per work change each year, compared to the previous year?
-- Technique: lag()
-- Project 2 requirement: period-over-period

WITH author_counts AS (
    SELECT COUNT(a.work_id) AS cnt, EXTRACT(YEAR FROM w.publication_date) as publication_year
    FROM works w
    JOIN authorships a ON a.work_id = w.id
    GROUP BY w.id
), all_years AS (
    SELECT generate_series(MIN(publication_year)::INT, MAX(publication_year)::INT) AS year
    FROM author_counts
), yearly_avgs AS (
    SELECT y.year, COALESCE(AVG(cnt), 0) AS avg_cnt
    FROM all_years y
    LEFT JOIN author_counts c ON y.year = c.publication_year
    GROUP BY y.year
),
yearly_comparison AS (
    SELECT year, avg_cnt, LAG(avg_cnt) OVER (ORDER BY year) AS previous_year_avg
    FROM yearly_avgs
)
SELECT year, avg_cnt, avg_cnt - LAG(avg_cnt) OVER (ORDER BY year) as yearly_change
FROM yearly_avgs
ORDER BY year;
