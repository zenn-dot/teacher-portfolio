# Teacher portfolio

Vue 3 + TypeScript frontend, FastAPI + PostgreSQL backend.

## Run it on your computer

You need Python 3.11+, Node 22+ and PostgreSQL (or Docker).

**1. Database**

    docker compose up -d

Without Docker, create a PostgreSQL user and database, both named `portfolio`
(password `portfolio`), or change `DATABASE_URL` in the next step.

**2. Backend**

    cd backend
    python -m venv .venv
    source .venv/bin/activate        # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    cp .env.example .env             # then set ADMIN_PASSWORD and SECRET_KEY
    alembic upgrade head
    python -m app.seed               # adds sample content, once
    uvicorn app.main:app --reload

**3. Frontend** (second terminal)

    cd frontend
    npm install
    npm run dev

Website: http://localhost:5173
Admin panel: http://localhost:5173/admin

## Before you publish

- Replace every "Sample" text, the name, email and city in the admin panel.
- `npm run build` in `frontend`, then run `uvicorn app.main:app` in `backend`.
  FastAPI serves the built site and the API together.
- Serve it over HTTPS. Behind a reverse proxy, start uvicorn with `--proxy-headers`
  so the rate limits see each visitor's real address.
- Rate limits are kept in memory, so run a single worker.
- Back up the database and `backend/uploads`.

## Changing the portraits

Replace the two files in `frontend/public/images`. Both must be transparent,
the same size and aligned. The transformation starts at the chest emblem:
adjust `--x` / `--y` in `HeroPortrait.vue` (and the hover outline, `.hit`) if the pose changes.

## Tests

The tests erase the database they run against, so give them their own,
with a name ending in `_test`:

    createdb -h localhost -U portfolio portfolio_test
    cd backend
    pip install -r requirements-dev.txt
    DATABASE_URL=postgresql+psycopg://portfolio:portfolio@localhost:5432/portfolio_test python -m pytest
