DROP TABLE IF EXISTS Title, Genre, Rating, Episode, Person, Profession, AlternateTitle, TitleGenre, TitleDirector, TitleWriter, TitlePrincipal, TitlePrincipalCharacter, PersonProfession CASCADE;

CREATE TABLE Title (
    tconst varchar PRIMARY KEY,
    titleType varchar,
    primaryTitle varchar,
    originalTitle varchar,
    isAdult boolean,
    startYear int,
    endYear int,
    runtimeMinutes int
);

CREATE TABLE Genre (
    genre_id int PRIMARY KEY,
    genre_name varchar UNIQUE NOT NULL
);

CREATE TABLE Rating (
    tconst varchar PRIMARY KEY REFERENCES Title(tconst),
    averageRating decimal,
    numVotes int
);

CREATE TABLE Episode (
    tconst varchar PRIMARY KEY,
    parentTconst varchar NOT NULL REFERENCES Title(tconst),
    seasonNumber int NOT NULL,
    episodeNumber int NOT NULL
);

CREATE TABLE Person (
    nconst varchar PRIMARY KEY,
    primaryName varchar,
    birthYear int,
    deathYear int
);

CREATE TABLE Profession (
    profession_id int PRIMARY KEY,
    profession_name varchar UNIQUE NOT NULL
);

CREATE TABLE AlternateTitle (
    tconst varchar REFERENCES Title(tconst),
    ordering int,
    PRIMARY KEY (tconst, ordering),
    title varchar,
    region varchar,
    language varchar,
    isOriginalTitle varchar
);

CREATE TABLE TitleGenre (
    tconst varchar REFERENCES Title(tconst),
    genre_id int REFERENCES Genre(genre_id),
    PRIMARY KEY (tconst, genre_id)
);

CREATE TABLE TitleDirector (
    tconst varchar REFERENCES Title(tconst),
    nconst varchar REFERENCES Person(nconst),
    PRIMARY KEY (tconst, nconst)
);

CREATE TABLE TitleWriter (
    tconst varchar REFERENCES Title(tconst),
    nconst varchar REFERENCES Person(nconst),
    PRIMARY KEY (tconst, nconst)
);

CREATE TABLE TitlePrincipal (
    tconst varchar REFERENCES Title(tconst),
    nconst varchar REFERENCES Person(nconst),
    ordering int,
    PRIMARY KEY (tconst, nconst, ordering),
    category varchar,
    job varchar
);

CREATE TABLE TitlePrincipalCharacter (
    tconst varchar,
    nconst varchar,
    ordering int,
    FOREIGN KEY (tconst, nconst, ordering) REFERENCES TitlePrincipal (tconst, nconst, ordering),
    character varchar,
    PRIMARY KEY (tconst, nconst, ordering, character)
);

CREATE TABLE PersonProfession (
    nconst varchar REFERENCES Person(nconst),
    profession_id int REFERENCES Profession(profession_id),
    PRIMARY KEY (nconst, profession_id)
);
