# 141. Заказ услуги и выбор уборки

*Часть 10. Сценарии от клика до базы* · 141 из 213

- `POST /api/account/bookings/{id}/service-orders` `{service_id, quantity, scheduled_at, comment}` → бронь блокируется (заказ и параллельная отмена идут по очереди) → `create_order` проверяет бронь, услугу, время → заказ со **снимком цены** → 201.
- Администратор ведёт заказ: `PATCH /api/admin/service-orders/{id}` `{status}`: `new → accepted → done`.
- `PATCH /api/account/housekeeping/{task_id}` `{slot}` — гость выбирает время уборки.

---

**Далее:** [142. Безопасность (1/2)](142-bezopasnost-1-2.md) →

← [140](140-otmena-gostem.md) · [оглавление](README.md)
