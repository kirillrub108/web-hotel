# 099. Ограничения целостности

*Часть 8. База данных* · 99 из 213

| Вид | Примеры |
|---|---|
| `PRIMARY KEY` | `id` во всех таблицах (автоинкремент) |
| `FOREIGN KEY` | См. таблицу связей |
| `NOT NULL` | Почти все поля; `NULL` допустим у `comment`, `promo_id`, `cancelled_at`, `phone`, `email_verified_at` |
| `UNIQUE` | `rooms.slug`, `users.email`, `promos.code`, `services.slug`, `sessions.token_hash`, `email_tokens.token_hash`; составной `(booking_id, date, kind)` у уборок |
| `CHECK` — допустимые значения | `bookings.status IN ('pending','confirmed','declined','cancelled')`, `users.role IN ('guest','admin')`, `users.crm_status IN ('regular','vip','blocked')`, `promos.kind IN ('percent','fixed')`, статусы заказов и уборок |
| `CHECK` — числа и даты | `check_out > check_in`, `guests >= 1`, `nights >= 1`, цены и скидки `>= 0`, `quantity BETWEEN 1 AND 20`, `valid_to >= valid_from`, `email = lower(email)` |
| `EXCLUDE` | `bookings_no_overlap` — см. ниже |

---

**Далее:** [100. Защита от двойного бронирования](100-zaschita-ot-dvoynogo-bronirovaniya.md) →

← [098](098-svyazi.md) · [оглавление](README.md)
