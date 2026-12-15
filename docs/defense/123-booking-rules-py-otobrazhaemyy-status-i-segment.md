# 123. booking_rules.py: отображаемый статус и сегмент

*Часть 9. Backend: разбор кода по файлам* · 123 из 213

**Отображаемый статус** — `display_status`: подтверждённая бронь показывается как «Проживание», если сегодня ≥ заезда,
и «Завершена», если сегодня ≥ выезда. В базе при этом остаётся `confirmed`.

**Сегмент клиента** — `client_segment`: 0 проживаний — новый, 1 — гость, 2 и больше — постоянный.

---

**Далее:** [124. `booking_lifecycle.py` — жизненный цикл брони](124-booking-lifecycle-py-zhiznennyy-tsikl-broni.md) →

← [122](122-booking-rules-py-tablitsa-pravil-avto-resheniya.md) · [оглавление](README.md)
