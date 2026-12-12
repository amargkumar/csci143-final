# CSCI 143 Final Project — Twitter Clone

## Overview
A database-backed Twitter-clone web app built on the Instagram tech stack:
**Flask (Python) + PostgreSQL**, containerized with **Docker**, and served behind
**nginx** in production. Users can create accounts, log in/out, post messages,
browse a paginated chronological feed, and run **full-text search** over all
messages with relevance ranking, match highlighting, and spelling suggestions.
The database holds **1,000,000+ users and 1,000,000+ messages**; every route is
backed by an appropriate index, and all SQL uses bound parameters (no SQL-injection surface).

## Architecture
- **web** — Flask app (dev: Flask server, prod: gunicorn). Raw SQL via SQLAlchemy `text()` with bound params.
- **postgres** — PostgreSQL 16. Schema auto-loaded from `services/postgres/schema.sql`; data persisted in the `pgdata` volume.
- **nginx** — reverse proxy in front of the web service (production only).

## Schema (`services/postgres/schema.sql`)
- `users(id_users PK, username UNIQUE, created_at)`
- `credentials(id_users PK→users, password_hash)` — passwords stored **hashed** (werkzeug)
- `tweets(id_tweets PK, id_users →users, created_at, text, search_vector)` — `search_vector` is a generated `tsvector`
- `words` — vocabulary for trigram spelling suggestions

Indexes: btree `tweets(created_at)` (feed), GIN `tweets(search_vector)` (FTS),
GIN-trigram `words(word)` (suggestions), UNIQUE btree `users(username)` (login / dup check).

## Build Instructions
### Development
    docker compose up -d --build
    docker compose exec web python load_data.py   # loads 1M users + 1M tweets
Then open http://localhost:8042

### Production
    docker compose -f docker-compose.prod.yml up -d --build
Served via nginx on http://localhost:8043

### Shut down
    docker compose down        # keeps the database (pgdata volume)
    docker compose down -v     # also deletes the database

## Routes
`/` (feed) · `/login` · `/logout` · `/create_account` · `/create_message` · `/search`

## Continuous Integration
GitHub Actions (`.github/workflows/tests.yml`) builds the containers, brings them
up, and confirms the site responds — the badge goes green only on a clean build.
