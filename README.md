# SafePlace — Shelters Aggregator

A map and catalog of shelters in Kyiv, with Ukrainian/English interface,
search, facility filters, shelter details, feedback and shelter suggestions.

- [Live frontend](https://sergio-zt.github.io/shelters-aggregator/)
- [Public API and Swagger](https://shelters-api.robik.net/docs)
- [Figma design](https://www.figma.com/design/4YpVF2wQVoAVgclRHq9FQO/Kyiv-Shelter-Finder)

## Architecture

This monorepo contains two separately deployed applications:

| Directory                  | Responsibility                                                                                                                        |
| -------------------------- | ------------------------------------------------------------------------------------------------------------------------------------- |
| `frontend/`                | React 19, TypeScript, Vite, MapLibre with OpenFreeMap tiles; features, reusable hooks, API adapters and local UK/EN JSON translations |
| `backend/app/`             | FastAPI routes (`api`), database operations (`crud`), SQLAlchemy models and Pydantic response/input schemas                           |
| `backend/alembic/`         | PostgreSQL migrations                                                                                                                 |
| `backend/tests/`           | API, database and import tests                                                                                                        |
| `backend/scripts/`         | Analyst CSV import                                                                                                                    |
| `.github/workflows/ci.yml` | Frontend and backend checks on push/PR                                                                                                |

The frontend fetches shelter coordinates and metadata from FastAPI. The map
renders those coordinates with custom pins; map tiles are provided separately.
The current frontend loads the catalog for map/filtering and uses the search
endpoint for text queries. The catalog and review endpoints keep their list
response by default for compatibility, but accept optional `skip` and `limit`
parameters for paginated consumers. Server-side spatial search is available on
the search endpoint and remains a planned frontend follow-up.
UI translations live on the frontend; the selected language currently persists
locally until a backend preference endpoint is available.

## Requirements

- Frontend: Node.js **22.12+** and npm.
- Backend without Docker: Python **3.14**, Poetry **2.4.3**, PostgreSQL.
- Full local stack: Docker Engine/Desktop with Docker Compose; Compose uses
  Python 3.14 and PostgreSQL 17. Node is still needed for the frontend.

## Quick start: frontend with deployed API

From the repository root:

```sh
cd frontend
npm ci
cp .env.example .env.local
npm run dev
```

Only copy env examples when the destination does not already exist. Open
http://localhost:5173. The example uses https://shelters-api.robik.net;
its CORS allowlist includes this exact localhost origin, not `127.0.0.1`.
Forms in this mode write to the real backend; use a local database for test submissions.

## Full local stack

From the repository root, copy `.env.example` to `.env` if needed and set local
credentials. Then start the API and database and apply migrations:

```sh
docker compose up --build -d backend db
docker compose exec backend sh -c 'cd backend && alembic upgrade head'
```

Swagger: http://localhost:8000/docs. Health: http://localhost:8000/health.
A healthy API with an empty database still has no shelters; import data separately.

Configure `frontend/.env.local`:

```dotenv
VITE_API_MODE=http
VITE_API_BASE_URL=/api
```

Run `npm ci` and `npm run dev` from `frontend/`. Vite proxies `/api` to
http://127.0.0.1:8000 and removes the prefix. Restart Vite after changing env.
For production, `/api` requires an equivalent reverse proxy; Vite's development
proxy is not included in the static build.

To stop containers, run `docker compose down`. The named database volume is retained.

## Environment variables

| Variable                                                           | Where                | Purpose                                                                                 |
| ------------------------------------------------------------------ | -------------------- | --------------------------------------------------------------------------------------- |
| `VITE_API_MODE`                                                    | Frontend, build time | HTTP by default; only exact `mock` enables fictional records with a visible DEMO notice |
| `VITE_API_BASE_URL`                                                | Frontend, build time | API origin or `/api` (default); never put secrets in `VITE_*` variables                 |
| `DATABASE_URL`                                                     | Backend              | Async SQLAlchemy URL; Compose uses `db:5432`, host clients use `localhost:5433`         |
| `CORS_ORIGINS`                                                     | Backend              | Comma-separated browser origins allowed to send credentialed API requests               |
| `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB`                | Root `.env`          | Local Compose database credentials/name                                                 |
| `TEST_DATABASE_URL`                                                | Backend tests        | Separate disposable async database; tests recreate its tables                           |
| `TEST_POSTGRES_USER`, `TEST_POSTGRES_PASSWORD`, `TEST_POSTGRES_DB` | Root `.env`          | Compose test database on host port 5434                                                 |

`.env`, `.env.local` and analyst data are not committed. Examples contain local
sample values, not production credentials. HTTP failures never activate mock data.

## Import shelters

Obtain the analyst CSV separately and place it at `backend/shelters_final_version.csv`.
It is not bundled with the repository. Copy it into an already-built container:

```sh
docker compose cp backend/shelters_final_version.csv backend:/app/backend/shelters_final_version.csv
docker compose exec backend python -m backend.scripts.import_places backend/shelters_final_version.csv
```

Records are matched by `shelter_id` and updated on repeated import. Rows with
missing coordinates or coordinates outside the accepted Kyiv bounds are skipped
and reported. Review the import output before treating the catalog as complete.

## Tests and checks

Frontend, from `frontend/`:

```sh
npm run check
```

This runs ESLint, TypeScript/production build, unit tests and Prettier.
Individual commands: `npm test`, `npm run lint`, `npm run build`,
`npm run format:check`.

Backend, from the repository root, start the dedicated test database:

```sh
docker compose up -d test_db
cd backend
poetry install --with dev --no-root
poetry run black --check .
poetry run flake8 .
poetry run pytest -q
```

For host-side tests, set both `DATABASE_URL` and `TEST_DATABASE_URL` to the
**disposable test database**, using the actual test credentials and `localhost:5434`.
Use an async URL such as `postgresql+asyncpg://USER:PASSWORD@localhost:5434/TEST_DB`.
Wait for PostgreSQL readiness before running tests. Tests drop/recreate tables;
never point them at production or your imported working database.
See [backend instructions](backend/README.md) for running tests inside Docker.

## CI and deployment

[CI workflow](.github/workflows/ci.yml) runs on branch pushes (except `gh-pages`)
and pull requests. Independent jobs check the frontend with Node 22 and the backend
with Python 3.14/Poetry, including migration upgrade and tests against a temporary
PostgreSQL 17 service. CI needs no production secrets and does not deploy.
Its PostgreSQL service follows the [GitHub service-container setup](https://docs.github.com/en/actions/tutorials/use-containerized-services/create-postgresql-service-containers).

GitHub Pages hosts only the frontend. `npm run build:pages` explicitly builds
against the public API; publishing currently uses the separate `gh-pages` branch.
Pushing source code does not automatically publish it. See [Pages deployment](frontend/PAGES.md).
The backend and database are hosted independently.

Requests include credentials for the anonymous visitor cookie. With Pages and
the API on different sites, browser third-party cookie blocking can affect writes.
Hosting both under the same site or a same-origin API proxy remains a follow-up.

## Further documentation

- [Frontend setup and UI](frontend/README.md)
- [API integration, contracts and limitations](frontend/API_INTEGRATION.md)
- [Backend endpoints and development](backend/README.md)
- [Latest integration QA](frontend/docs/QA-2026-12-04.md)
- [License](LICENSE)
