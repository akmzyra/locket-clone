# Locket Clone

A small Locket-style "close friends" photo sharing app, built as a portfolio project.

- **Backend:** FastAPI + PostgreSQL (SQLAlchemy), JWT auth, photos stored on local disk
- **Frontend:** Svelte + Vite, custom hash router, no framework bloat
- **Features:** register/login, add friends (request → accept), upload a photo to your friends' feed, comment, react with emoji

## Project layout

```
locket-clone/
  backend/     FastAPI app
  frontend/    Svelte + Vite app
  docker-compose.yml   local Postgres for development
```

## 1. Start the database

```bash
docker compose up -d
```

This runs Postgres on `localhost:5432` with user/password/db all set to `locket` (matches the backend's default `.env.example`).

If you'd rather use a Postgres you already have running, just point `DATABASE_URL` in `backend/.env` at it.

## 2. Run the backend

```bash
cd backend
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

The API comes up on `http://localhost:8000`. Tables are created automatically on first run (no migrations needed for this scope). Interactive API docs: `http://localhost:8000/docs`.

## 3. Run the frontend

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. Vite proxies `/api` and `/uploads` to the backend, so no CORS config is needed in dev beyond what's already set.

## Trying it out

1. Register two accounts (e.g. `alice` and `bob`) in two browser tabs or profiles.
2. From one account, go to **Friends** and add the other by username.
3. Accept the request from the other account.
4. Go to **Send** and upload a photo — it'll show up in the other account's **Feed**, where they can react and comment.

## Notes on scope

This is intentionally a "simple system" for a portfolio, not production hardening:

- No password reset / email verification flow
- No rate limiting
- No pagination on the feed (capped at 100 most recent)
- Photos are stored on local disk, not object storage — fine for a demo, would need S3/GCS for real deployment
- No automated test suite — the core flows (register, friend request/accept, upload, feed visibility, comments, reactions, and the friends-only privacy boundary) were manually verified end-to-end against a live Postgres instance during development

## Ideas if you want to extend it

- Push notifications / websockets for live feed updates (the actual "widget" feel)
- Avatar upload
- Photo expiry (Locket photos are meant to feel ephemeral/small)
- Pagination and infinite scroll
- Rewriting the frontend router with SvelteKit if you want SSR/routing conventions
