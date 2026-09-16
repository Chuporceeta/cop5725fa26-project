DROP TABLE IF EXISTS imdb_movie, imdb_person, imdb_movie_genres, imdb_movie, nicknames, imdb_movie_episodes, imdb_person_best_hits, imdb_movie_characters, imdb_movie_crew CASCADE;

CREATE TABLE imdb_movie (
    id text PRIMARY KEY,
    type text,
    primary_title text,
    original_title text,
    is_adult smallint,
    start_year smallint,
    end_year smallint,
    runtime_min smallint,
    rating numeric(2, 1),
    rating_votes bigint
);

CREATE TABLE imdb_person (
    id text PRIMARY KEY,
    name text,
    birthyear smallint,
    deathyear smallint,
    profession text
);

CREATE TABLE imdb_movie_nicknames (
    movie_id text PRIMARY KEY REFERENCES imdb_movie(id),
    titel text,
    region text,
    language text,
    type text,
    attributes text,
    is_original_title bool
);

CREATE TABLE imdb_movie_genres (
    movie_id text REFERENCES imdb_movie(id),
    genre text,
    PRIMARY KEY (movie_id, genre)
);

CREATE TABLE imdb_movie_episodes (
    id text PRIMARY KEY,
    parent_show_id text REFERENCES imdb_movie(id),
    season_num smallint,
    episode_num smallint
);

CREATE TABLE imdb_person_best_hits (
    person_id text REFERENCES imdb_person(id),
    movie_id text REFERENCES imdb_movie(id),
    PRIMARY KEY (person_id, movie_id)
);

CREATE TABLE imdb_movie_characters (
    movie_id text REFERENCES imdb_movie(id),
    person_id text references imdb_person(id),
    character text,
    PRIMARY KEY (movie_id, person_id, character)
);

CREATE TABLE imdb_movie_crew (
    movie_id text REFERENCES imdb_movie(id),
    person_id text REFERENCES imdb_person(id),
    job_title text,
    PRIMARY KEY (movie_id, person_id, job_title),
    preferred_job_title text
);