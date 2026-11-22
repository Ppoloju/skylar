#!/bin/sh
# Container start: bring the database up to date, then serve.
#
# Migrations run here rather than in the image build because the database only
# exists at run time. `exec` makes uvicorn PID 1's child, so `docker stop`
# reaches it directly.
set -eu

alembic -c /app/apps/api/alembic.ini upgrade head
exec uvicorn skylar_api.main:create_app --factory \
    --host 0.0.0.0 --port 8000 --workers 1 \
    --log-config /app/apps/api/uvicorn-log.json
