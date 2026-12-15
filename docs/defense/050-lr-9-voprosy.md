# 050. ЛР 9: вопросы

*Часть 3. Теория по лабораторным (Django)* · 50 из 213

Вопросы:

- **Чем `get` отличается от `filter`?** `get` — один объект или исключение; `filter` — набор (возможно пустой).
- **Что будет при `get` несуществующего id?** Исключение `DoesNotExist` → ошибка 500. Правильнее `get_object_or_404`.
- **Аналог в курсовой:** `db.scalars(select(Room))` ↔ `all()`; `.where(...)` ↔ `filter()`; `db.get(Room, id)` ↔ `get()`; при отсутствии — явный `HTTPException(404)` (см. `room_by_slug` в [rooms.py](../../backend/app/routers/rooms.py)).

---

**Далее:** [051. ЛР 10. Формы: создание записи](051-lr-10-formy-sozdanie-zapisi.md) →

← [049](049-lr-9-zaprosy-orm.md) · [оглавление](README.md)
