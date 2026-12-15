# 150. Возможности Nuxt в проекте

*Часть 12. Frontend: Nuxt и Vue* · 150 из 213

| Что | Зачем | Где |
|---|---|---|
| `useFetch(url, { query })` | Загрузка данных: при SSR выполняется на сервере, результат едет в браузер вместе со страницей; повторяет запрос при изменении реактивного `query`; отдаёт `data`, `status`, `error`, `refresh` | Страницы |
| `$fetch(url, { method, body })` | Разовый запрос по действию пользователя | Отправка форм |
| `useState('ключ', ...)` | Общее состояние, безопасное при SSR | `useCurrentUser` |
| `callOnce` | Выполнить один раз: на сервере, без повтора в браузере | `load()` — один запрос `/api/auth/me` на открытие сайта |
| `useRequestFetch()` | При SSR пробрасывает cookie браузера в запрос к API | `useCurrentUser` |
| `defineNuxtRouteMiddleware` | Код перед открытием страницы | `auth.global.ts` |
| `navigateTo(...)` | Переход/редирект | Вход, middleware |
| `useHead({ title })` | Заголовок вкладки и мета-теги | Все страницы |
| `createError({ statusCode: 404, fatal: true })` | Показать страницу ошибки | `rooms/[slug].vue` |
| `useRuntimeConfig()` | Настройки из переменных окружения | Минимальная длина пароля |
| `routeRules` | Прокси `/api/**` | `nuxt.config.ts` |

**`useFetch` или `$fetch`?** `useFetch` — чтобы *показать* данные на странице (работает с SSR, не дублирует запрос
после гидратации). `$fetch` — чтобы *выполнить действие* по клику (POST/PATCH/DELETE).

---

**Далее:** [151. `useCurrentUser` — кто вошёл](151-usecurrentuser-kto-voshel.md) →

← [149](149-odnofaylovyy-komponent-vue-direktivy-shablona.md) · [оглавление](README.md)
