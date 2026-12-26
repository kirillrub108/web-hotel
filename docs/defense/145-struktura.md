# 145. Структура

*Часть 12. Frontend: Nuxt и Vue* · 145 из 213

```text
frontend/
├── app/
│   ├── app.vue                 корневой компонент: шапка, <NuxtPage />, подвал
│   ├── error.vue               страница ошибки (404, 503)
│   ├── pages/                  23 страницы; путь файла = адрес
│   ├── components/             19 компонентов (AppHeader, BookingForm, RoomCard, StatusBadge...)
│   ├── composables/            useCurrentUser.ts — текущий пользователь
│   ├── middleware/             auth.global.ts — закрытые разделы
│   ├── utils/                  apiError, booking, promo, services — чистые функции
│   ├── types.ts                типы ответов API
│   └── assets/css/main.css     общие стили
├── public/                     статические файлы (Manrope, AVIF-фотографии, SVG-карта)
├── nuxt.config.ts              конфигурация
└── package.json                зависимости и скрипты
```

---

**Далее:** [146. Структура: маршрутизация по файлам](146-struktura-marshrutizatsiya-po-faylam.md) →

← [144](144-bezopasnost-ogranicheniya-i-proverka-prav.md) · [оглавление](README.md)
