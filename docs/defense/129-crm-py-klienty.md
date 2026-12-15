# 129. `crm.py` — клиенты

*Часть 9. Backend: разбор кода по файлам* · 129 из 213

`client_select` — **один запрос** на всех клиентов: подзапрос с `GROUP BY user_id` считает проживания, ночи, выручку,
дату последнего проживания (`count().filter(...)`, `sum().filter(...)`), затем `LEFT JOIN` к `users`.
Без N+1: не делается отдельный запрос на каждого клиента.

`search_condition` — поиск по имени и email без учёта регистра (`ILIKE`), по телефону — по цифрам
(`regexp_replace` убирает всё, кроме цифр). `escape_like` экранирует `%` и `_`, чтобы они искались как символы.

---

**Далее:** [130. `room_service.py` и `housekeeping.py`](130-room-service-py-i-housekeeping-py.md) →

← [128](128-promos-py-promokody.md) · [оглавление](README.md)
