CREATE EXTENSION IF NOT EXISTS pg_trgm;

CREATE TABLE users (
    id_users   BIGSERIAL PRIMARY KEY,
    username   TEXT        NOT NULL UNIQUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE credentials (
    id_users      BIGINT PRIMARY KEY REFERENCES users(id_users),
    password_hash TEXT   NOT NULL
);

CREATE TABLE tweets (
    id_tweets     BIGSERIAL PRIMARY KEY,
    id_users      BIGINT      NOT NULL REFERENCES users(id_users),
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
    text          TEXT        NOT NULL,
    search_vector tsvector GENERATED ALWAYS AS (to_tsvector('english', text)) STORED
);

CREATE INDEX idx_tweets_created_at ON tweets (created_at DESC);
CREATE EXTENSION IF NOT EXISTS rum;
CREATE INDEX idx_tweets_fts ON tweets USING rum (search_vector rum_tsvector_ops);

CREATE TABLE words (word TEXT PRIMARY KEY);
CREATE INDEX idx_words_trgm ON words USING gin (word gin_trgm_ops);
