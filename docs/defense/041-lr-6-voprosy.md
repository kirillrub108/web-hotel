# 041. ЛР 6: вопросы

*Часть 3. Теория по лабораторным (Django)* · 41 из 213

Вопросы:

- **Почему у `ProductInstance` связи с двумя таблицами?** Экземпляр относится к одному продукту и имеет один статус («На складе», «В заказе»).
- **Аналог в курсовой:** `Booking.room_id = mapped_column(ForeignKey("rooms.id"))` и `room = relationship()`. Правила удаления те же: `CASCADE` (события, заказы, уборки удаляются с бронью), `SET NULL` (`booking_events.actor_user_id`), `RESTRICT` (акцию и услугу с ссылками удалить нельзя).

---

**Далее:** [042. ЛР 7. Страницы сайта: представления и маршруты](042-lr-7-stranitsy-sayta-predstavleniya-i-marshruty.md) →

← [040](040-lr-6-on-delete-i-vidy-svyazey.md) · [оглавление](README.md)
