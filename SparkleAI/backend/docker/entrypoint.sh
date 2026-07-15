#!/usr/bin/env bash
set -euo pipefail

# Prestart migration step: run before every container start so schema is
# always current. `depends_on: condition: service_healthy` in compose means
# Postgres is already accepting connections by the time this runs, but we
# retry a few times to absorb the rare race where the healthcheck passed a
# split second before the server was fully ready to serve new connections.
# A real migration failure (bad SQL, conflicting revision, etc.) still fails
# loudly and stops the container — this is NOT a blanket retry-forever loop.
MAX_ATTEMPTS=5
ATTEMPT=1
until alembic upgrade head; do
    if [ "$ATTEMPT" -ge "$MAX_ATTEMPTS" ]; then
        echo "alembic upgrade head failed after ${MAX_ATTEMPTS} attempts — aborting startup" >&2
        exit 1
    fi
    echo "alembic upgrade head failed (attempt ${ATTEMPT}/${MAX_ATTEMPTS}), retrying in 3s..." >&2
    ATTEMPT=$((ATTEMPT + 1))
    sleep 3
done

echo "Migrations applied. Starting application..."
exec "$@"
