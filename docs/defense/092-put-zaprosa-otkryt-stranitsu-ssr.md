# 092. Путь запроса: открыть страницу (SSR)

*Часть 7. Архитектура и путь запроса* · 92 из 213

Пользователь вводит `http://localhost:3000/rooms`:

1. Браузер шлёт `GET /rooms` в контейнер `frontend`.
2. Nuxt запускает [app.vue](../../frontend/app/app.vue): `useCurrentUser().load()` запрашивает `/api/auth/me` (с cookie браузера) — кто вошёл.
3. Срабатывает глобальный middleware [auth.global.ts](../../frontend/app/middleware/auth.global.ts): `/rooms` не закрытый раздел — пропускает.
4. Страница [rooms/index.vue](../../frontend/app/pages/rooms/index.vue) вызывает `useFetch('/api/rooms')` — запрос уходит через прокси в `backend`.
5. FastAPI находит обработчик `list_rooms`, зависимость `get_db` открывает сессию БД, выполняется `SELECT ... FROM rooms ORDER BY price_per_night`.
6. Объекты `Room` превращаются в JSON по схеме `RoomOut`.
7. Nuxt подставляет данные в шаблон и возвращает браузеру **готовый HTML** вместе с данными.
8. Браузер показывает страницу, загружает JavaScript, Vue **гидратирует** разметку. Повторного запроса за номерами нет — данные приехали со страницей.

---

**Далее:** [093. Путь запроса: действие в браузере](093-put-zaprosa-deystvie-v-brauzere.md) →

← [091](091-klyuchevoe-reshenie-proksi-vmesto-cors.md) · [оглавление](README.md)
