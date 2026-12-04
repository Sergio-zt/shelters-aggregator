# GitHub Pages з публічним API

Сайт: https://sergio-zt.github.io/shelters-aggregator/
API: https://shelters-api.robik.net (документація: /docs).

`cd frontend && npm ci && npm run build:pages` створює `dist-pages`
з base `/shelters-aggregator/` і явно вмикає HTTP API незалежно від `.env.local`.
Карта й каталог використовують реальні дані (3605 записів на 2026-11-29).
Відгуки та пропозиції надсилаються на справжній бекенд: не створюйте тестовий спам.
Для окремої демонстраційної збірки з 8 точками є `npm run build:pages:mock`.
Демозбірка показує постійну позначку DEMO з поясненням, що укриття вигадані.
Обидві команди перезаписують ту саму папку результату.

Локальний запуск: скопіювати `.env.example` у `.env.local`, `npm run dev`,
відкрити http://localhost:5173. Саме цей origin дозволений CORS бекенда;
127.0.0.1 або інший порт не є еквівалентом. Для локального бекенда
можна змінити `VITE_API_BASE_URL` на `/api` (Vite proxy → localhost:8000).

Усі HTTP-запити мають `credentials: include`. Перед записом перегляду,
відгуком чи пропозицією викликається `/visitor`. Бекенд виставляє cookie
HttpOnly, Secure, SameSite=None. Політика блокування сторонніх cookie
у браузері може обмежувати її збереження навіть із credentials.

Pages уже налаштовано: Deploy from a branch → `gh-pages` → `/ (root)`.
Гілка містить лише збірку та `.nojekyll`. Для оновлення зібрати `build:pages`,
клонувати `gh-pages` у тимчасову папку, замінити файли, зберігши `.git`,
додати `.nojekyll`, зробити коміт і push без force. Дочекатися успішного
Pages deployment. Push вихідного коду сам по собі сайт не оновлює.
Мердж інтеграційної гілки в main для цієї публікації не потрібний.
