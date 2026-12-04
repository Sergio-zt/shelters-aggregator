# Frontend / backend integration

Current state: 2026-11-29. Public API: https://shelters-api.robik.net,
Swagger: https://shelters-api.robik.net/docs. Pages builds explicitly use HTTP.
For local development copy `.env.example` to `.env.local` and run `npm run dev`
at http://localhost:5173 (the backend CORS allowlist includes this origin).
Without environment configuration the transport defaults to HTTP at `/api`.
Only explicit `VITE_API_MODE=mock` enables fictional records; a persistent
localized DEMO banner identifies that mode. API failures never enable mock.

Verified public catalog: 3605 records, all accepted by the adapter in UK/EN.
Catalog and details now include `name`. Facility `icon_name` is still absent;
the existing aliases for localized names remain necessary. All fetches include
credentials. View tracking now initializes `/visitor` before POSTing a view;
visitor failure does not retry or post a view, and does not block the details UI.
The server sets Secure, HttpOnly, SameSite=None cookies; browser third-party
cookie policies can still affect persistence. Language preferences remain local
until a user preference endpoint is supplied; translations are local JSON.

Validation: 55 unit tests, ESLint, TypeScript/Vite build, Prettier, Pages build;
public catalog/filter/detail requests and local browser catalog/details.
No synthetic reviews or suggestions were submitted to production.

The following Docker instructions are an alternative for a local backend.

## Start with the project Docker environment

From the repository root, create `.env` from `.env.example` if it does not exist,
then configure local values. Never commit credentials or overwrite an existing env.

```sh
docker compose up --build -d
docker compose exec backend sh -c "cd backend && alembic upgrade head"
```

Import the analyst CSV using the root README instructions. If the CSV was added
after building the image, copy it into the container first:

```sh
docker compose cp backend/shelters_final_version.csv backend:/app/backend/shelters_final_version.csv
docker compose exec backend python -m backend.scripts.import_places backend/shelters_final_version.csv
```

Check `/health`, `/places` and `/filters` at `http://127.0.0.1:8000`.
Health alone does not confirm database readiness. Swagger is at `/docs`.
An empty database legitimately returns no shelters.

In `frontend/.env.local`:

```dotenv
VITE_API_MODE=http
VITE_API_BASE_URL=/api
```

From `frontend`, use Node 22.12+:

```sh
npm ci
npm run dev
```

Vite proxies `/api/*` to `http://127.0.0.1:8000/*`, removing the prefix and preserving
query parameters and cookies. Restart Vite after changing env. This proxy is for
development; production needs equivalent reverse-proxy routing or configured
cross-origin cookies/CORS. VITE variables are public and must contain no secrets.

## Current API contract

| Operation              | Route / behavior                                       |
| ---------------------- | ------------------------------------------------------ |
| Catalog and map points | GET /places                                            |
| Districts              | GET /filters → districts                               |
| Search                 | GET /places/search?q=...&limit=100&skip=...            |
| Detail panel           | GET /places/{id}                                       |
| Visitor cookie         | GET /visitor before form submissions                   |
| Website feedback       | POST /reviews                                          |
| Shelter feedback       | POST /places/{id}/reviews                              |
| Suggest shelter        | POST /suggestion                                       |
| Language               | Temporary localStorage preference; no backend endpoint |

Reviews send `{author_name, text}`, with limits 100/2000 characters. The shelter ID
is in the route. Suggestions send address, normalized type code, facilities and
details. Requests include credentials. Pending forms prevent duplicate clicks;
errors retain drafts. Failed requests, including 429, use the existing error/retry UI.
A client abort does not guarantee that a server-side write was cancelled.

Search follows pages until a partial page; cancellation stops further requests and
page errors reject partial results. Results are presented after the complete query.
For very large datasets, incremental UI pagination remains a possible improvement.
Search covers shelter addresses/types, not arbitrary street geocoding.

## Architecture and data

Components → cancellable hooks → AppApi → mock/http transport → DTO adapters.
`useShelterCatalog` loads catalog/districts; `usePlaceSearch` debounces and aborts old
queries; `useShelterDetails` fetches by ID with loading/error/retry; `useApiSubmit`
handles forms. Details reject mismatched IDs; filters reject malformed envelopes.

Adapters handle multilingual type, capacity_tier and operating_hours; district_id
with lookup or embedded district; facility objects with ID/name. Current facility
icon/filter mapping uses known Ukrainian/English aliases pending stable icon codes.
Unknown access remains unknown. Missing names use a neutral ID-based label.
Invalid coordinates and duplicate/missing IDs are rejected, with existing UI warnings.
GeoJSON uses [longitude, latitude]. MapLibre/OpenFreeMap and original pins remain.
Changing locale adapts cached records without refetching details or resetting camera.

Local UI dictionaries are `src/i18n/uk.json` and `en.json`. HTTP mode stores language
under `safeplace.language`; this is explicitly local, not a server preference.
Mock mode separately uses `safeplace.mock.preferences.v1`. Do not reintroduce requests
to placeholder /preferences, /districts, /shelters or /feedback routes.

## Verified and remaining work

Frontend checks cover transport, DTO normalization, translations and existing UI
logic. Run `npm run check` from frontend. Live local smoke checks verified catalog,
filters, search, details, missing IDs, visitor cookies, review and suggestion
persistence; the actual frontend transport also passed through Vite to PostgreSQL.
Multi-page search failure/cancellation is covered with controlled responses.

The live setup used host Python 3.13 and PostgreSQL 14 because Docker installation
was blocked by network failures. This differs from the declared Python 3.14 and
PostgreSQL 17 container environment, which still needs verification. Local env,
virtualenv, synthetic CSV and personal handoff files are not committed.
No new visual/motion/Lighthouse audit was performed for this integration.

Await backend clarification on access semantics, facility icon_name exposure,
missing catalog/detail names, language preferences and real analyst data.
The frontend currently filters facilities/area locally; /filters facility/type
options are not yet wired as a complete dynamic UI vocabulary. View analytics uses POST /places/{id}/views after successful detail loading.
The request is best effort and is not retried automatically; analytics failure
does not block details. A new opening resets tracking; locale changes and retries
of the same opening do not reset it. Production deployment is pending.

## Confirmed language design — 2026-11-23

Backend supplies the selected user locale (uk/en). All UI copy remains in local
frontend JSON dictionaries; switching selects the corresponding dictionary.
No translation-text endpoint is needed. Exact preference read/update routes are
still required before replacing the temporary local preference storage.

View transport and actual persistence through Vite/PostgreSQL verified on
2026-11-23. Frontend check passes (48 tests). Browser lifecycle/motion verification
has not been repeated; transport tests do not prove React lifecycle behavior.

## Analyst data import — 2026-11-24

Source: shelters_final_version.csv, Google Drive file 11kzEzkUW817qL6zvGPrB4T0F3yEHIRsr.
3968 source rows; 2806 imported; 1127 missing coordinates and 35 outside the
importer's Kyiv bounds skipped. No duplicate source IDs. Original CSV retained
locally and ignored by Git. Imported into separate safeplace_analyst_local DB;
old safeplace_integration_local synthetic data preserved.
Local API on 8000 now uses safeplace_analyst_local. Restart with:
`DATABASE_URL=postgresql+asyncpg://nester@localhost:5432/safeplace_analyst_local backend/.venv/bin/uvicorn backend.app.main:app --host 127.0.0.1 --port 8000`
Frontend proxy verified: 2806 catalog records, 10 districts, 2806 valid adapted
points, 42 metro search matches. Data import does not verify address/coordinate
accuracy. Existing backend name/access/icon questions remain open.

## Full-data audit — 2026-11-25

See [audit report](design/verification/analyst-data-2026-11-25/README.md).
48 tests, lint/build/format pass. Live catalog has 2806 rows (~1.74 MB).
Browser verified details, clusters, Wi-Fi filtering (403), locale switching,
Escape from search and recovery through Retry after a deliberate API outage.
The list mounts all 2806 cards (32,621 DOM nodes); bounded rendering is a priority.
Search suggestions need addresses to distinguish repeated building names.
Catalog/detail name and access semantics remain backend dependencies; imported
free-form values often only have uk. Docker and Lighthouse remain unverified.
The analyst dataset is now available; the earlier pending-data note is superseded.

## Rendering and search follow-up — 2026-11-25

Catalog and search now render 40 results initially, with an explicit Show more
control adding batches of 40. All results remain reachable and the map still
receives the full filtered collection. The shared useProgressiveList hook resets
on changed input and focuses the first appended result for keyboard navigation.
This is incremental rendering, not virtualization or server pagination.
Search subtitles now include localized addresses and avoid repeating the heading.
50 tests and lint/build/format pass; live browser verified append/reset, keyboard
focus, final partial search batch and narrow-screen addresses. See
[follow-up plan](IMPROVEMENT_PLAN.md) for remaining work and verification details.

## Compression and performance — 2026-11-26

Backend now applies GZipMiddleware to responses >=1000 bytes (level 5) when
clients accept gzip. Catalog JSON is unchanged; measured transfer through Vite
preview falls from 1,741,652 to 81,093 bytes. GeoJSON serialization is memoized;
cluster text now uses the same locale number formatting as its accessible label.
Production Lighthouse: mobile 98, desktop 99; other categories 100. Full details,
raw reports and motion checks: [performance audit](design/verification/performance-2026-11-26/README.md).
These local results supersede the earlier unverified-Lighthouse note, not the
pending Docker/production deployment checks.

## Confirmed facility semantics and mapping

Backend clarified: availability means access for everyone; open_24_7 means
24/7 access **during alerts**, not permanently open. Other known codes are
wifi, electricity, pets, ramp and toilet. Frontend now maps icon_name (preferred),
then code, then known old Ukrainian/English facility names to existing icons.
Unknown explicit codes do not fall back to potentially misleading display names.

Availability and alert-hours are separate optional booleans in the UI model.
Present facilities in the current positive-only list mean true. Missing entries
remain unknown. Explicit boolean value on a coded facility and direct boolean
availability/open_24_7 fields are supported defensively; their final wire format
is not yet confirmed. False restricts the availability badge; open_24_7 alone
never implies public access. Legacy explicit access remains supported for mocks.
The 24/7 filter and detail copy explicitly say during alerts. Public access with
unknown hours has a separate label, without assuming any schedule.

Live local catalog check: 2806 records; 2379 availability true, 2223 open_24_7
true, 427 availability unknown, 403 Wi-Fi. These counts describe source claims,
not real-time opening status. Name/icon_name DTO additions remain backend work.
54 tests and full frontend check pass, including independent/combined filters,
explicit false, missing data, stable icon codes and old-label compatibility.

## Public deployment verification (2026-11-29)

Source integration commit: `2927d71`; Pages artifact commit: `f839a38`.
GitHub Pages deployment completed successfully. Browser checks on localhost:5173
and the published Pages URL loaded the real catalog, map clusters and details
without console errors. Local EN switching and address search for «Палладіна»
returned real results. Searching «Академмістечко» returned no matches despite
that name being in the catalog: the public search contract describes matching
address/type, so name search remains a backend follow-up. Missing English
object fields correctly fall back to Ukrainian; interface translations are local.
Cookie attributes and credentialed transport were checked, but persistence under
browser third-party cookie blocking was not independently verified.

## Maintenance after mentor review (2026-12-04)

HTTP is now the default; explicit mock builds show a localized DEMO notice.
Root README describes the monorepo. GitHub CI checks both apps, migrations and
backend tests on disposable PostgreSQL 17 (Python 3.14/Poetry 2.4.3), with no
production credentials. Both jobs passed on `2394e3a`.

The first App refactoring extracts initial preview configuration into
`features/shelters/preview.ts` and geographic candidate selection into
`catalogSelectors.ts`, consumed by `useShelterResults`. The current search,
map-bounds precedence and filter behavior remain unchanged. Five regression
tests cover radius, ordering, source immutability, bounds precedence and preview
state; the frontend suite now has 64 tests. Browser checked real catalog and
176 ramp-filter results without console errors. Search coordination and drawer composition were the next extraction step.

Search coordination now lives in `hooks/useSearchController.ts`: query/selection,
localized selected-place label, request state, dismissal, input focus and search
panel presence. `features/shelters/AppOverlays.tsx` renders the existing drawers
and their exit transition wrapper; App retains cross-feature navigation callbacks.
No API contract, request pagination, motion timing or styles changed.

Validation: 64 tests, lint, TypeScript/Vite and Prettier; browser checked address
search, choosing a result, Escape restoring the previous choice, EN→UK label,
details→feedback→details, and mobile menu→suggestion→close. Exit state remained
mounted during transition and was then removed, with no console errors or
horizontal overflow at 390 px. No review or suggestion was submitted.
