# SafePlace — handoff для нового акаунта

Оновлено: **2026-12-09**. Це короткий робочий контекст для продовження проєкту
в іншому акаунті. Детальні контракти й історичні перевірки залишаються у
`README.md`, `frontend/API_INTEGRATION.md`, `frontend/PAGES.md` та
`frontend/docs/QA-2026-12-04.md`.

## Що це за проєкт

SafePlace — карта й каталог укриттів Києва. Є українська та англійська мови,
пошук, фільтри, карта MapLibre, деталі укриття, відгук і пропозиція додати
укриття.

Репозиторій: https://github.com/Sergio-zt/shelters-aggregator

- Live Pages: https://sergio-zt.github.io/shelters-aggregator/
- Public API: https://shelters-api.robik.net
- Swagger: https://shelters-api.robik.net/docs
- Figma: https://www.figma.com/design/4YpVF2wQVoAVgclRHq9FQO/Kyiv-Shelter-Finder

## Поточний стан

Робоча гілка: `feat/frontend-api-integration`.

- Останній source commit: `85aaefb` — винесено пошук і рендеринг модалок з
  `App.tsx`.
- Pages artifact commit: `66563de` — зібрано з `85aaefb` і опубліковано в
  `gh-pages`.
- CI для source commit `85aaefb` успішний: frontend і backend jobs зелені.
- Робоче дерево на момент створення цього файлу чисте.
- `main` не містить останніх frontend-інтеграцій; перед merge потрібно створити
  PR з `feat/frontend-api-integration` і перевірити конфлікти.

На публічному API є **3605 укриттів**. `GET /places` і `GET /filters` працюють,
деталі містять `name`. Англійські назви багатьох об’єктів у базі порожні, тому
frontend коректно показує український fallback.

## Як запустити frontend

Потрібен Node.js **22.12+**.

```sh
cd frontend
npm ci
cp .env.example .env.local   # тільки якщо .env.local ще немає
npm run dev
```

Відкривати потрібно **http://localhost:5173**, а не `127.0.0.1`: саме цей
origin дозволений CORS бекенда.

`.env.example` підключає публічний API:

```dotenv
VITE_API_MODE=http
VITE_API_BASE_URL=https://shelters-api.robik.net
```

Для локального backend через Vite proxy:

```dotenv
VITE_API_MODE=http
VITE_API_BASE_URL=/api
```

Mock не вмикається автоматично. Він доступний тільки при точному
`VITE_API_MODE=mock`; у цьому режимі зверху показується локалізована позначка
`DEMO — fictional shelters` / `DEMO — вигадані укриття`.

## Як запустити повний локальний stack

Потрібні Docker Desktop/Engine і Compose.

```sh
cp .env.example .env       # не перезаписувати наявний .env
docker compose up --build -d backend db
docker compose exec backend sh -c 'cd backend && alembic upgrade head'
```

Backend: http://localhost:8000/docs. Health: http://localhost:8000/health.
Frontend з `/api` проксі працює через `npm run dev` у `frontend/`.

Compose використовує PostgreSQL 17: backend DB доступна з host на `localhost:5433`,
test DB — на `localhost:5434`. Тестова база окрема: backend-тести видаляють і
створюють таблиці, тому ніколи не підставляти production URL.

CSV аналітика не зберігається в Git. Якщо він доступний локально, покласти його
як `backend/shelters_final_version.csv` і виконати:

```sh
docker compose cp backend/shelters_final_version.csv backend:/app/backend/shelters_final_version.csv
docker compose exec backend python -m backend.scripts.import_places backend/shelters_final_version.csv
```

## Перевірки

Frontend:

```sh
cd frontend
npm run check
```

Це запускає ESLint, TypeScript/Vite build, unit-тести й Prettier. На останній
перевірці: **64 frontend tests passed**.

Backend:

```sh
cd backend
poetry install --with dev --no-root
poetry run black --check .
poetry run flake8 .
poetry run pytest -q
```

GitHub Actions: `.github/workflows/ci.yml`. Він запускається на push і PR,
перевіряє frontend на Node 22, backend на Python 3.14/Poetry 2.4.3, міграції
та тести на тимчасовому PostgreSQL 17. CI не деплоїть сайт.

## API-контракт, який використовує frontend

- `GET /places` — повний каталог для карти й локальних фільтрів.
- `GET /filters` — districts; facilities і place types також повертаються,
  але UI поки має локальну vocabulary/mapping.
- `GET /places/search?q=...&limit=100&skip=...` — текстовий пошук.
- `GET /places/{id}` — деталі.
- `GET /visitor` — встановлює `visitor_id` cookie.
- `POST /places/{id}/views` — перегляд деталі.
- `POST /reviews` — відгук про сайт.
- `POST /places/{id}/reviews` — відгук про укриття.
- `POST /suggestion` — пропозиція нового укриття.

Усі запити frontend робить з `credentials: 'include'`. Перед POST відгуку,
пропозиції або перегляду викликається `/visitor`. Cookie має Secure, HttpOnly,
SameSite=None. Pages і API зараз на різних доменах, тому Safari/iOS та інші
браузери з блокуванням third-party cookies можуть ламати збереження visitor ID.

## Важливі frontend-рішення

- MapLibre/OpenFreeMap — реальна карта; піни — локальні Figma SVG, координати
  приходять з API. GeoJSON порядок координат: `[longitude, latitude]`.
- UI-тексти зберігаються локально у `frontend/src/i18n/uk.json` та `en.json`.
  Backend має передавати обрану мову, але endpoint preference ще не узгоджений;
  зараз HTTP режим зберігає мову в `localStorage` (`safeplace.language`).
- Facility mapping: спочатку `icon_name`, потім `code`, потім старі українські/
  англійські назви. Відомі коди: `wifi`, `electricity`, `pets`, `ramp`, `toilet`,
  `availability`, `open_24_7`.
- `availability` означає доступність для всіх; `open_24_7` — цілодобовий доступ
  під час тривог. Це різні ознаки.
- `App.tsx` уже розвантажений: preview у `features/shelters/preview.ts`,
  фільтрація в `catalogSelectors.ts`/`useShelterResults.ts`, пошук у
  `useSearchController.ts`, модалки в `AppOverlays.tsx`.
- Redux не встановлювався: стан локальний і поки достатньо хуків.
- Search currently loads the catalog and separately pages through `/places/search`;
  backend radius search is not integrated.

## Що ще не закрито

Це найважливіша частина handoff — не вважати ці пункти готовими:

1. **TP263-79 / cookies між доменами.** Потрібен same-origin `/api` proxy або
   спільний домен frontend/API. `credentials: include` сам по собі не обходить
   політику third-party cookies.
2. **TP263-82 / єдиний пошук.** Узгодити з backend, чи frontend переходить на
   серверний пошук/радіус/пагінацію, або лишає повний каталог. Пошук за адресою
   працює, але `Академмістечко` через API досі повертає порожньо.
3. **Бекенд безпека й модерація (TP263-72–78).** Rate limiting зараз прив’язаний
   до змінної cookie й memory-only; немає Redis/IP limit. Публічні review response
   досі містять `visitor_id`. Немає admin moderation flow для reviews/suggestions.
4. **`average_rating`.** Поле є, але review не має rating; треба додати rating і
   обчислення або прибрати поле.
5. **Backend dependency/config.** Повторну валідацію visitor cookie треба винести
   у FastAPI dependency; CORS і DB URL централізувати через Settings.
6. **Пагінація.** `/places` і `/reviews` зараз не мають query pagination.
7. **TP263-85/86.** Потрібні конкретні кроки відтворення від команди: пристрій,
   укриття, URL/стан, очікуваний і фактичний результат. Без цього баги не можна
   надійно відтворити.

## GitHub Pages deployment

Pages — окрема гілка `gh-pages`, root `/`, `.nojekyll`. Source push не оновлює
Pages автоматично. Без force push оновлення робиться так:

```sh
cd frontend
npm run build:pages
```

Потім клонувати `gh-pages` у тимчасову папку, замінити вміст на `dist-pages`,
залишити `.git`, додати `.nojekyll`, створити commit і push у `origin gh-pages`.
Після цього перевірити Pages deployment і live HTML/assets. Останній успішний
artifact: `66563de`.

## Передача новому акаунту

1. Клонувати репозиторій і перейти на `feat/frontend-api-integration`.
2. Перевірити, що Git credentials належать новому акаунту; не переносити токени
   в `.env` або README.
3. `cd frontend && npm ci && npm run check`.
4. Для локального API перевірити exact origin `http://localhost:5173`.
5. Перед merge переглянути `git diff main...feat/frontend-api-integration` і
   статус CI.
6. Для подальшої роботи спочатку узгодити з backend задачі TP263-79/82 та
   безпекові TP263-72–78.

Не робити production POST відгуку/пропозиції під час smoke-тестів без окремої
тестової бази: ці endpoint-и реально записують дані й мають rate limit.
