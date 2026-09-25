DROP TABLE IF EXISTS works, authors, sources, institutions, funders, topics, authorships, affiliations, locations, work_topics, citations, funding CASCADE;

CREATE TABLE works (
    id text PRIMARY KEY,
    title text,
    type text NOT NULL,
    language text,
    publication_date date
);
COMMENT ON TABLE works IS 'A work is any scholarly document. Every other entity connects to a work.';

CREATE TABLE authors (
    id text PRIMARY KEY,
    name text NOT NULL
);
COMMENT ON TABLE authors IS 'An author is a person who writes works.';

CREATE TABLE sources (
    id text PRIMARY KEY,
    name text NOT NULL,
    type text NOT NULL
);
COMMENT ON TABLE sources IS 'A source is a venue where works appear.';

CREATE TABLE institutions (
    id text PRIMARY KEY,
    name text NOT NULL,
    type text
);
COMMENT ON TABLE institutions IS 'An institution is an organization that works/authors are affiliated with.';

CREATE TABLE funders (
    id text PRIMARY KEY,
    name text NOT NULL
);
COMMENT ON TABLE funders IS 'A funder is an organization that funds research (works).';

CREATE TABLE topics (
    id text PRIMARY KEY,
    name text NOT NULL,
    subfield text NOT NULL
);
COMMENT ON TABLE topics IS 'A topic is a research area. Every work is assigned up to 3 topics.';


CREATE TABLE authorships (
    work_id text REFERENCES works(id) NOT NULL,
    author_id text REFERENCES authors(id) NOT NULL,
    PRIMARY KEY (work_id, author_id),
    author_position text NOT NULL,
    is_corresponding boolean NOT NULL
);
COMMENT ON TABLE authorships IS 'An authorship is the join between a work and one of its authors.';

CREATE TABLE affiliations (
    work_id text REFERENCES works(id) NOT NULL,
    institution_id text REFERENCES institutions(id) NOT NULL,
    PRIMARY KEY (work_id, institution_id)
);
COMMENT ON TABLE affiliations IS 'An affiliation is the join between a work and one of its authors'' related institutions for that work.';

CREATE TABLE locations (
    work_id text REFERENCES works(id) NOT NULL,
    source_id text REFERENCES sources(id) NOT NULL,
    PRIMARY KEY (work_id, source_id),
    is_oa boolean,
    is_published boolean
);
COMMENT ON TABLE locations IS 'A location is a place where a version of a work is available.';

CREATE TABLE work_topics (
    work_id text REFERENCES works(id) NOT NULL,
    topic_id text REFERENCES topics(id) NOT NULL,
    PRIMARY KEY (work_id, topic_id),
    score float NOT NULL
);
COMMENT ON TABLE work_topics IS 'A work is about up to three topics.';

CREATE TABLE citations (
    work_id text REFERENCES works(id) NOT NULL,
    reference_id text REFERENCES works(id) NOT NULL CHECK (reference_id <> work_id),
    PRIMARY KEY (work_id, reference_id)
);
COMMENT ON TABLE citations IS 'A citation is the join between a work and another work that it cites.';

CREATE TABLE funding (
    work_id text REFERENCES works(id) NOT NULL,
    funder_id text REFERENCES funders(id) NOT NULL,
    PRIMARY KEY (work_id, funder_id)
);
COMMENT ON TABLE funding IS 'A work can be funded by multiple funders.';
