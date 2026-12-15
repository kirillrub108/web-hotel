# 183. Вопросы: база данных (70–74)

*Часть 16. Банк вопросов с ответами* · 183 из 213

70. **Перечислите таблицы.** `hotels`, `rooms`, `users`, `sessions`, `email_tokens`, `bookings`, `booking_events`, `promos`, `services`, `service_orders`, `housekeeping_tasks`.

71. **Какая таблица центральная?** `bookings`: связана с номером, пользователем, акцией; к ней относятся события, заказы, уборки.

72. **Как исключено двойное бронирование?** `EXCLUDE USING gist (room_id WITH =, daterange(check_in, check_out) WITH &&) WHERE (status = 'confirmed')`.

73. **Подтверждена бронь 13–15. Пройдёт ли 10–13?** Да: диапазоны полуоткрытые, выезд и заезд в один день не пересекаются.

74. **Зачем `btree_gist`?** Чтобы в GiST-индексе сравнивать `room_id` оператором `=`.

---

**Далее:** [184. Вопросы: база данных (75–79)](184-voprosy-baza-dannyh-75-79.md) →

← [182](182-voprosy-arhitektura-63-69.md) · [оглавление](README.md)
