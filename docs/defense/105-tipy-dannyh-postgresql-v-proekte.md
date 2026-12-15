# 105. Типы данных PostgreSQL в проекте

*Часть 8. База данных* · 105 из 213

| Тип | Что это | Где |
|---|---|---|
| `serial` / `integer` | Целое, автоинкремент | `id`, цены в рублях |
| `varchar(n)` | Строка до n символов | `slug`, `email`, `status` |
| `text` | Строка без ограничения | Описания, комментарии |
| `boolean` | Истина/ложь | `is_available`, `is_active` |
| `date` | Дата | `check_in`, `check_out` |
| `timestamptz` | Дата и время с поясом | `created_at`, `expires_at` |
| `json` | JSON-документ | `rooms.amenities` |
| `varchar[]` | Массив строк | `reason_codes` |

Цены — целые рубли (`int`): нет ошибок округления, копейки гостинице не нужны.

---

**Далее:** [106. Backend: разбор кода по файлам](106-backend-razbor-koda-po-faylam.md) →

← [104](104-resheniya-o-kotoryh-sprashivayut-prochie-resheniya.md) · [оглавление](README.md)
