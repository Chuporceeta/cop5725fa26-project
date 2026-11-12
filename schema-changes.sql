-- Speeds up b01-lookup-author-by-id (point lookup on id)
CREATE INDEX IF NOT EXISTS idx_authors_name
    ON authors (name);

-- Speeds up b02-lookup-work-by-title (point lookup on title)
CREATE INDEX IF NOT EXISTS idx_works_title
    ON works (title);

-- Speeds up b03-range-works-by-year (range scan on publication_date)
CREATE INDEX IF NOT EXISTS idx_works_year
    ON works (publication_date);

-- Speeds up b04-range-work_topics-by-score (range scan on score)
CREATE INDEX IF NOT EXISTS idx_work_topics_score
    ON work_topics (score);

-- Speeds up b05-agg-work_topics-by-topic
CREATE INDEX IF NOT EXISTS idx_work_topics_topic
    ON work_topics (topic_id);

-- Speeds up b06-agg-works-by-type
CREATE INDEX IF NOT EXISTS idx_works_type
    ON works (type);

-- Speeds up b07-join-works-authorships
CREATE INDEX IF NOT EXISTS idx_authorships_corresponding
    ON authorships(work_id, author_id)
    WHERE is_corresponding = TRUE;
CREATE INDEX IF NOT EXISTS idx_works_id_title
    ON works(id, title);
ALTER DATABASE cop5725fa26_project
    SET random_page_cost = 3;


VACUUM (ANALYZE);