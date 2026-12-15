# 146. Структура: маршрутизация по файлам

*Часть 12. Frontend: Nuxt и Vue* · 146 из 213

**Маршрутизация по файлам** (вместо `urls.py`):

| Файл | Адрес |
|---|---|
| `pages/index.vue` | `/` |
| `pages/rooms/index.vue` | `/rooms` |
| `pages/rooms/[slug].vue` | `/rooms/lyuks` — динамический параметр `route.params.slug` |
| `pages/account/bookings/[id].vue` | `/account/bookings/15` |
| `pages/admin/clients/index.vue` | `/admin/clients` |

**Автоимпорт:** компоненты, composables, функции из `utils/` и API Vue/Nuxt (`ref`, `computed`, `useFetch`) доступны без `import`.

---

**Далее:** [147. Однофайловый компонент Vue](147-odnofaylovyy-komponent-vue.md) →

← [145](145-struktura.md) · [оглавление](README.md)
