# 133. Роутеры: как читать обработчик

*Часть 9. Backend: разбор кода по файлам* · 133 из 213

Как читать любой обработчик — на примере [admin_rooms.py](../../backend/app/routers/admin_rooms.py):

```python
@router.patch("/{room_id}", response_model=RoomOut)                 # метод, путь, схема ответа
def update_room(room_id: int,                                       # параметр пути, приведён к int
                payload: RoomIn,                                    # тело запроса, проверено Pydantic
                db: Session = Depends(get_db)) -> Room:             # зависимость: сессия БД
    room = db.get(Room, room_id)                                    # SELECT по первичному ключу
    if room is None:
        raise HTTPException(status_code=404, detail="Номер не найден")
    for field, value in payload.model_dump().items():               # схема → словарь
        setattr(room, field, value)                                 # записать поля в объект
    db.commit()                                                     # UPDATE + фиксация
    return room                                                     # объект → JSON по RoomOut
```

Откуда FastAPI берёт аргументы: имя из пути (`{room_id}`) → параметр пути; `Query(...)` или простой тип не из пути →
параметр строки запроса; схема Pydantic → тело JSON; `Depends(...)` → зависимость.

Пагинация в админке: `limit` (1–100, по умолчанию 20) и `offset`; ответ `{items, total}`.
`joinedload(Booking.room)` подгружает связанные объекты тем же запросом (без N+1).

---

**Далее:** [134. Регистрация и подтверждение почты](134-registratsiya-i-podtverzhdenie-pochty.md) →

← [132](132-routery.md) · [оглавление](README.md)
