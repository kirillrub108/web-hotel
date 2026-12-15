# 159. Настройки

*Часть 13. Инфраструктура: Docker, настройки, миграции, сид* · 159 из 213

Все настройки — переменные окружения; файл `.env` необязателен, значения по умолчанию заданы в `docker-compose.yml`.

| Группа | Переменные |
|---|---|
| База | `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` → `DATABASE_URL` |
| Сайт и почта | `APP_BASE_URL`, `MAIL_BACKEND`, `RESEND_API_KEY`, `MAIL_FROM`, `ADMIN_NOTIFY_EMAIL` |
| Учётные записи | `ADMIN_EMAIL`, `ADMIN_PASSWORD`, `SEED_DEMO`, `DEMO_PASSWORD`, `PASSWORD_MIN_LENGTH` |
| Сессии | `SESSION_TTL_GUEST_DAYS` (14), `SESSION_TTL_ADMIN_HOURS` (12), `COOKIE_SECURE` |
| Бронирование | `HOTEL_TZ`, `FREE_CANCEL_HOURS` (48), `AUTO_CONFIRM_MAX_NIGHTS` (7), `AUTO_CONFIRM_MAX_TOTAL` (60000), `AUTO_CONFIRM_MAX_LEAD_DAYS` (180), `MAX_STAY_NIGHTS` (30), `MAX_LEAD_DAYS` (365), `MAX_PENDING_PER_CLIENT` (3) |
| Услуги | `ROOM_SERVICE_HOURS` (08:00-23:00) |

---

**Далее:** [160. Настройки: почему окружение](160-nastroyki-pochemu-okruzhenie.md) →

← [158](158-docker-s-nulya-komandy.md) · [оглавление](README.md)
