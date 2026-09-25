-- q03.sql
-- Question: How many topics does each authors' works span (and across how many works)?
-- Difficulty: easy

SELECT a.id, a.name, count(DISTINCT wt.topic_id) AS num_topics, count(DISTINCT wt.work_id) AS num_works
FROM authorships au
JOIN work_topics wt USING (work_id)
JOIN authors a ON au.author_id = a.id
GROUP BY a.id
ORDER BY num_topics DESC;
