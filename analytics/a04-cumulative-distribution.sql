-- a04-cumulative-distribution.sql
-- Question: Which works rank in the top 25% of topic-relevance scores for all of their related topics?
-- Technique: cume_dist()
-- Project 2 requirement: cumulative distribution

WITH score_cdfs as (
    SELECT work_id, score, topic_id, CUME_DIST() OVER (PARTITION BY topic_id ORDER BY score) as cdf
    FROM work_topics
)
SELECT w.id, w.title, MIN(cdfs.cdf), MAX(cdfs.cdf)
FROM score_cdfs cdfs
JOIN works w ON cdfs.work_id = w.id
GROUP BY w.id
HAVING COUNT(*) > 1 AND MIN(cdfs.cdf) >= 0.75
ORDER BY MIN(cdfs.cdf) DESC
