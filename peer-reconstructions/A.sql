-- Peer reconstruction of your ER diagram. Reviewer identity withheld.

-- reconstructER11.sql
-- region Tables with no foreign keys

--! Just as a memo, IDs imply number, I made them text here because of your diagram, but bigint is a much faster comparison in terms of indexes and keys :)
drop table if exists authors cascade;
create table if not exists authors(
    id text,
    full_name text not null,
    constraint pk_authors primary key (id)
);

drop table if exists sources cascade;
create table if not exists sources(
    id text,
    name text not null,
    type text not null,
    constraint pk_sources primary key (id)
);

drop table if exists topics cascade;
create table if not exists topics(
    id text,
    name text not null,
    subfield text not null,
    constraint pk_topics primary key (id)
);

drop table if exists funders cascade;
create table if not exists funders(
    id text,
    name text not null,
    constraint pk_funders primary key (id)
);

drop table if exists institutions cascade;
create table if not exists institutions(
    id text,
    name text not null,
    type text not null,
    status text not null,
    constraint pk_institutions primary key (id)
);

drop table if exists works cascade;
create table if not exists works(
    id text,
    title text not null,
    type text not null,
    language text not null,
    publication_date date not null,
    constraint pk_works primary key (id)
);

--Weak Entity Tables

drop table if exists funding cascade;
create table if not exists funding(
    work_id text not null, --FK Works Table
    funder_id text not null, --FK Funders Table
    constraint pk_funding primary key (work_id, funder_id),
    constraint fk_funding_work foreign key (work_id) references works(id) on delete cascade,
    constraint fk_funding_funders foreign key (funder_id) references funders(id) on delete cascade
);

drop table if exists affiliations cascade;
create table if not exists affiliations(
    work_id text not null, --FK Works Table
    institution_id text not null, --FK Institutions Table
    constraint pk_affiliations primary key (work_id, institution_id),
    constraint fk_affiliations_work foreign key (work_id) references works(id) on delete cascade,
    constraint fk_affiliations_institutions foreign key (institution_id) references institutions(id) on delete cascade
);

--! Table in schema is named references... that is a reserved keyword so we changed it :)
drop table if exists work_references cascade; 
create table if not exists work_references(
    work_id text not null, --FK Works Table
    reference_id text not null check(reference_id != work_id), --FK Works Table again (Also fun check to make sure a work doesn't reference itself :) )
    constraint pk_work_references primary key (work_id, reference_id),
    constraint fk_work_references_work foreign key (work_id) references works(id) on delete cascade,
    constraint fk_work_references_reference foreign key (reference_id) references works(id) on delete cascade
);

drop table if exists work_topics cascade;
create table if not exists work_topics(
    work_id text not null, --FK Works Table
    topic_id text not null, --FK Topics Table
    score double precision, --I assume this is nullable
    constraint pk_work_topics primary key (work_id, topic_id),
    constraint fk_work_topics_work foreign key (work_id) references works(id) on delete cascade,
    constraint fk_work_topics_topic foreign key (topic_id) references topics(id) on delete cascade
);

drop table if exists locations cascade;
create table if not exists locations(
    work_id text not null, --FK Works Table
    source_id text not null, --FK Sources Table
    is_oa boolean not null,
    is_published boolean not null,
    constraint pk_locations primary key (work_id, source_id),
    constraint fk_locations_work foreign key (work_id) references works(id) on delete cascade,
    constraint fk_locations_source foreign key (source_id) references sources(id) on delete cascade
);

drop table if exists authorships cascade;
create table if not exists authorships(
    work_id text not null, --FK Works Table
    author_id text not null, --FK Authors Table
    author_position text not null, --I want to assume this is an order, which would be a number, but your diagram has it as text, so I went with that
    is_corresponding boolean not null, --No idea if this is the full column name, but the diagram cuts off after g :)
    constraint pk_authorships primary key (work_id, author_id),
    constraint fk_authorships_work foreign key (work_id) references works(id) on delete cascade,
    constraint fk_authorships_author foreign key (author_id) references authors(id) on delete cascade
);