-- b03-range-works-by-year.sql
-- Question: How many works were published in each of the last 6 months of 2025?
-- Pattern: range scan on works.publication_date

SELECT EXTRACT(MONTH FROM publication_date)as month, count(*)
FROM works
WHERE publication_date BETWEEN '2025-07-01' AND '2025-12-31'
GROUP BY month
ORDER BY month;