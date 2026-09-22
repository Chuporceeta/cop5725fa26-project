-- Peer reconstruction of your ER diagram. Reviewer identity withheld.

/*
The diagram shows which columns are foreign keys, but it does not show
cardinality or whether the relationships are optional. I treated each row in
an association table as requiring its referenced rows, while allowing a parent
row to have no matching association rows. When multiple columns in one table
are marked as keys, I used them together as a composite primary key. Since the
diagram does not show nullability, I left the non-key columns nullable.
*/

DROP TABLE IF EXISTS work_topics CASCADE;
DROP TABLE IF EXISTS locations CASCADE;
DROP TABLE IF EXISTS authorships CASCADE;
DROP TABLE IF EXISTS "references" CASCADE;
DROP TABLE IF EXISTS affiliations CASCADE;
DROP TABLE IF EXISTS funding CASCADE;
DROP TABLE IF EXISTS topics CASCADE;
DROP TABLE IF EXISTS sources CASCADE;
DROP TABLE IF EXISTS works CASCADE;
DROP TABLE IF EXISTS authors CASCADE;
DROP TABLE IF EXISTS funders CASCADE;
DROP TABLE IF EXISTS institutions CASCADE;

-- Information about institutions connected to the works.
CREATE TABLE institutions (
    id text PRIMARY KEY,
    name text,
    type text,
    status text
);

-- Organizations that funded the works.
CREATE TABLE funders (
    id text PRIMARY KEY,
    name text
);

-- Names and IDs for authors.
CREATE TABLE authors (
    id text PRIMARY KEY,
    full_name text
);

-- Basic information about each research work.
CREATE TABLE works (
    id text PRIMARY KEY,
    title text,
    type text,
    language text,
    publication_date date
);

-- Journals, repositories, or other places where works appear.
CREATE TABLE sources (
    id text PRIMARY KEY,
    name text,
    type text
);

-- Topics used to classify the works.
CREATE TABLE topics (
    id text PRIMARY KEY,
    name text,
    subfield text
);

-- Connects each work to its funders.
CREATE TABLE funding (
    work_id text NOT NULL,
    funder_id text NOT NULL,
    PRIMARY KEY (work_id, funder_id),
    FOREIGN KEY (work_id) REFERENCES works (id),
    FOREIGN KEY (funder_id) REFERENCES funders (id)
);

-- Connects each work to its institutions.
CREATE TABLE affiliations (
    work_id text NOT NULL,
    institution_id text NOT NULL,
    PRIMARY KEY (work_id, institution_id),
    FOREIGN KEY (work_id) REFERENCES works (id),
    FOREIGN KEY (institution_id) REFERENCES institutions (id)
);

-- Records each author on a work and their role.
CREATE TABLE authorships (
    author_id text NOT NULL,
    work_id text NOT NULL,
    author_position text,
    is_corresponding boolean,
    PRIMARY KEY (author_id, work_id),
    FOREIGN KEY (author_id) REFERENCES authors (id),
    FOREIGN KEY (work_id) REFERENCES works (id)
);

-- Records which works cite other works.
CREATE TABLE "references" (
    work_id text NOT NULL,
    reference_id text NOT NULL,
    PRIMARY KEY (work_id, reference_id),
    FOREIGN KEY (work_id) REFERENCES works (id),
    FOREIGN KEY (reference_id) REFERENCES works (id)
);

-- Records the source locations for each work.
CREATE TABLE locations (
    work_id text NOT NULL,
    source_id text NOT NULL,
    is_oa boolean,
    is_published boolean,
    PRIMARY KEY (work_id, source_id),
    FOREIGN KEY (work_id) REFERENCES works (id),
    FOREIGN KEY (source_id) REFERENCES sources (id)
);

-- Records each work's topics and their scores.
CREATE TABLE work_topics (
    work_id text NOT NULL,
    topic_id text NOT NULL,
    score double precision,
    PRIMARY KEY (work_id, topic_id),
    FOREIGN KEY (work_id) REFERENCES works (id),
    FOREIGN KEY (topic_id) REFERENCES topics (id)
);
