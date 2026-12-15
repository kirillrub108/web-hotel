# 161. Миграции Alembic

*Часть 13. Инфраструктура: Docker, настройки, миграции, сид* · 161 из 213

| Миграция | Что делает |
|---|---|
| `0001_initial` | `hotels`, `rooms`, `bookings`; расширение `btree_gist`; ограничение `bookings_no_overlap` |
| `0002_accounts` | `users`, `sessions`, `email_tokens` |
| `0003_booking_lifecycle` | Бронь привязана к пользователю; статусы `pending/confirmed/declined/cancelled`; снимок цены; `booking_events`; `users.crm_status` |
| `0004_crm_promos` | `promos`; `bookings.promo_id`; `users.crm_note` |
| `0005_services_housekeeping` | `services`, `service_orders`, `housekeeping_tasks` |

---

**Далее:** [162. Миграции Alembic: файл миграции](162-migratsii-alembic-fayl-migratsii.md) →

← [160](160-nastroyki-pochemu-okruzhenie.md) · [оглавление](README.md)
