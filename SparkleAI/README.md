# SparkleAI

Monorepo for the SparkleAI jewelry virtual try-on platform.

```
backend/    FastAPI backend (multi-tenant API, auth/RBAC, products, assets,
            try-on sessions, analytics, admin reporting). See backend/README.md.
frontend/   Next.js admin/storefront frontend. See frontend/README.md.
```

## Quick start

Backend (Docker Compose — Postgres + MinIO + API):

```powershell
cd backend
docker compose up -d --build
```

Frontend:

```powershell
cd frontend
npm install
npm run dev
```

See each subfolder's own README for full setup, environment variables, testing, and architecture notes.
