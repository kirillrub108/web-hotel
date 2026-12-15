# 097. Одиннадцать таблиц

*Часть 8. База данных* · 97 из 213

| Таблица | Сущность | Назначение | Ключевые поля |
|---|---|---|---|
| `hotels` | Гостиница | Одна строка со сведениями для сайта | `name`, `address`, `phone`, `check_in_time`, `check_out_time` |
| `rooms` | Номер (категория) | Каталог номеров | `slug` (уник.), `price_per_night`, `capacity`, `area`, `amenities` (JSON), `is_available` |
| `users` | Пользователь | Гости и администраторы | `email` (уник.), `password_hash`, `role`, `crm_status`, `crm_note`, `is_active`, `email_verified_at`, `consent_at` |
| `sessions` | Сессия | Вход в систему | `user_id`, `token_hash` (уник.), `expires_at` |
| `email_tokens` | Токен почты | Ссылки подтверждения почты и сброса пароля | `user_id`, `purpose`, `token_hash`, `expires_at`, `used_at` |
| `bookings` | Бронирование | **Центральная таблица** | `room_id`, `user_id`, `check_in`, `check_out`, `guests`, `status`, `nights`, `price_per_night`, `discount`, `total_price`, `promo_id`, `reason_codes` |
| `booking_events` | Событие брони | Журнал переходов статуса | `booking_id`, `from_status`, `to_status`, `actor`, `actor_user_id`, `reason_codes`, `reason_text` |
| `promos` | Акция | Промокоды, общие и персональные | `code` (уник.), `kind`, `value`, `valid_from`, `valid_to`, `min_nights`, `room_id`, `user_id`, `is_active` |
| `services` | Услуга | Каталог услуг | `slug` (уник.), `category`, `price`, `unit`, `is_active`, `sort_order` |
| `service_orders` | Заказ услуги | Заказ к брони | `booking_id`, `service_id`, `quantity`, `unit_price`, `total`, `scheduled_at`, `status` |
| `housekeeping_tasks` | Задача уборки | Уборка номера на дату | `booking_id`, `room_id`, `date`, `kind`, `slot`, `status`, `done_at` |

---

**Далее:** [098. Связи](098-svyazi.md) →

← [096](096-poryadok-zapuska.md) · [оглавление](README.md)
