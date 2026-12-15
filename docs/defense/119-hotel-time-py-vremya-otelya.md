# 119. `hotel_time.py` — время отеля

*Часть 9. Backend: разбор кода по файлам* · 119 из 213

`hotel_now()`, `hotel_today()`, `hotel_datetime(day, "14:00")` — всё в поясе `HOTEL_TZ` (`Europe/Moscow`).
Сервер живёт по UTC: в 01:00 по Москве на сервере ещё «вчера», и бронь на сегодня считалась бы бронью на завтра.
Функции вызываются через модуль (`hotel_time.hotel_today()`), чтобы тесты могли «перевести часы» подменой.

---

**Далее:** [120. `booking_rules.py` — правила без базы](120-booking-rules-py-pravila-bez-bazy.md) →

← [118](118-passwords-py-politika-paroley.md) · [оглавление](README.md)
