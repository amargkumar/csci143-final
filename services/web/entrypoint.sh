#!/bin/sh
echo "waiting for postgres..."
until python -c "import os,sqlalchemy; sqlalchemy.create_engine(os.environ['DATABASE_URL']).connect()" 2>/dev/null; do
  sleep 2
done
echo "postgres is up"
exec "$@"
