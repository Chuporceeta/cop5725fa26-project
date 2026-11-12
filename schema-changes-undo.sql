DROP INDEX IF EXISTS idx_authors_name;
DROP INDEX IF EXISTS idx_works_title;
DROP INDEX IF EXISTS idx_works_year;
DROP INDEX IF EXISTS idx_work_topics_score;
DROP INDEX IF EXISTS idx_work_topics_topic;
DROP INDEX IF EXISTS idx_works_type;
DROP INDEX IF EXISTS idx_authorships_corresponding;
DROP INDEX IF EXISTS idx_works_id_title;
ALTER DATABASE cop5725fa26_project
    SET random_page_cost = 4;

VACUUM (ANALYZE);