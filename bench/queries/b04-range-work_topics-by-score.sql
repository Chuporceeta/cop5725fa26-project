-- b04-range-work_topics-by-score.sql
-- Question: Which works-topic pairs have a topic score above 0.8?
-- Pattern: range scan on work_topics.score

SELECT *
FROM work_topics
WHERE score > 0.8
ORDER BY score;