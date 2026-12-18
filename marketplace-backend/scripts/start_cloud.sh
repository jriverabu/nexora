#!/bin/sh
# Start command of the free Render service: migrate, seed, run both workers beside the API.
set -e
alembic upgrade head
python -m scripts.seed
python -m scripts.seed_business
(while true; do python -m app.workers.quotation_worker; sleep 5; done) &
(while true; do python -m app.workers.email_worker; sleep 5; done) &
exec uvicorn --factory app.main:create_app --host 0.0.0.0 --port "${PORT:-8000}" --no-access-log
