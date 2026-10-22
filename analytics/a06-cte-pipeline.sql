-- a06-cte-pipeline.sql
-- Question: For any pair of topics, what are relevant works with a high number of citations and authors?
-- Technique: CTE pipeline
-- Project 2 requirement: multi-step transformation

WITH topic_pairs AS (
    SELECT t1.id AS topic1_id, t2.id AS topic2_id
    FROM topics t1
    JOIN topics t2 ON t1.id > t2.id
), relevant_works AS (
    SELECT tp.topic1_id, tp.topic2_id, wt1.work_id, wt1.score AS score1, wt2.score AS score2,
           cume_dist() OVER (PARTITION BY (tp.topic1_id, tp.topic2_id) ORDER BY (wt1.score+wt2.score)/2 DESC) AS score_cdf
    FROM topic_pairs tp
    JOIN work_topics wt1 ON wt1.topic_id = tp.topic1_id
    JOIN work_topics wt2 ON wt1.work_id = wt2.work_id AND wt2.topic_id = tp.topic2_id
), citation_counts AS (
    SELECT w.id, count(*) as num_citations
    FROM works w
    JOIN citations c ON c.reference_id = w.id
    GROUP BY w.id
), citation_author_counts AS (
    SELECT w.id, MAX(num_citations) as num_citations, COUNT(DISTINCT a.author_id) as num_authors
    FROM citation_counts w
    JOIN authorships a ON w.id = a.work_id
    GROUP BY w.id
)
SELECT t1.name AS topic1, t2.name AS topic2, w.title, rw.score1, rw.score2, c.num_citations, c.num_authors
FROM relevant_works rw
JOIN works w ON rw.work_id = w.id
JOIN topics t1 ON rw.topic1_id = t1.id
JOIN topics t2 ON rw.topic2_id = t2.id
JOIN citation_author_counts c ON rw.work_id = c.id
WHERE rw.score_cdf > 0.9
ORDER BY t1.id, t2.id, rw.score1 DESC, rw.score2 DESC, c.num_citations DESC, c.num_authors DESC
