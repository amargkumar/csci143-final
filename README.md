# CSCI 143 Final Project: Twitter Clone

This is my final project for CSCI 143. It's a twitter clone, a webpage where you can
make an account, log in, post messages, see a feed of everyone's messages, and search
through them. It runs on flask and postgres inside docker, with nginx in front for the
production setup. The database has over 1,000,000 users and over 1,000,000 messages, and
every page is backed by an index so it stays fast. All the SQL uses bound parameters, so
there's no SQL injection.

## How it's set up
- web: the flask app. In dev it runs the flask server, in prod it runs gunicorn. It
  talks to postgres with raw SQL through SQLAlchemy, using bound parameters.
- postgres: postgres 16. The schema loads itself from services/postgres/schema.sql on
  startup, and the data lives in the pgdata volume so it doesn't disappear when I bring
  the containers down.
- nginx: sits in front of the web service in production.

## The tables (services/postgres/schema.sql)
- users: id_users (primary key), username (unique), created_at
- credentials: id_users, password_hash. Passwords are hashed with werkzeug, never stored as plain text.
- tweets: id_tweets (primary key), id_users, created_at, text, and a generated search_vector for full text search
- words: a list of words I use for the spelling suggestions

Indexes: a btree on tweets(created_at) for the feed, a GIN index on tweets(search_vector)
for search, a GIN trigram index on words for the suggestions, and the unique btree on
users(username) that I use to log people in and to check for duplicate accounts.

## How to run it
Dev:

    docker compose up -d --build
    docker compose exec web python load_data.py

That loads the million users and million tweets. Then go to http://localhost:8042

Prod:

    docker compose -f docker-compose.prod.yml up -d --build

That one is served through nginx on http://localhost:8043

To shut it down:

    docker compose down      keeps the database
    docker compose down -v   also deletes the database

## Routes
/ (the feed), /login, /logout, /create_account, /create_message, /search

## Tests
I set up a github action (.github/workflows/tests.yml) that builds the containers,
brings them up, and checks that the site responds. It only passes if everything builds
and runs with no errors.
