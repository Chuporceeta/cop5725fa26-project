-- b05-agg-work_topics-by-topic.sql
-- Question: How many works are categorized under each topic?
-- Pattern: aggregation over work_topics.topic_id

SELECT topic_id, count(*)
FROM work_topics
GROUP BY topic_id
ORDER BY count DESC;