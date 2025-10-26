#!/usr/bin/env bash
docker compose run --rm test-api alembic upgrade head
sleep 1
docker compose exec -T -e PGPASSWORD=qwerty test-db psql -U pguser -d test_db -f - < seed.sql
