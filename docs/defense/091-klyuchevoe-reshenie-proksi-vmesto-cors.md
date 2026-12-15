# 091. Ключевое решение: прокси вместо CORS

*Часть 7. Архитектура и путь запроса* · 91 из 213

В [nuxt.config.ts](../../frontend/nuxt.config.ts):

```ts
routeRules: { '/api/**': { proxy: `${apiBase}/api/**` } }
```

Любой запрос на `/api/...` сервер Nuxt (движок Nitro) пересылает на backend. Для браузера сайт и API — **один адрес**
(`localhost:3000`).

- **Same-origin policy** — браузер запрещает JavaScript читать ответы с другого *origin* (схема + хост + порт).
- **CORS** — механизм, которым сервер разрешает такие запросы заголовками `Access-Control-Allow-*`.
- У меня origin один, поэтому CORS **не нужен**, и cookie сессии остаётся «своей» (first-party): работает `SameSite=Lax`.

Внутри сети Docker контейнеры видят друг друга по именам сервисов: `API_BASE=http://backend:8000`,
в `DATABASE_URL` хост — `db`.

---

**Далее:** [092. Путь запроса: открыть страницу (SSR)](092-put-zaprosa-otkryt-stranitsu-ssr.md) →

← [090](090-tri-konteynera.md) · [оглавление](README.md)
