# 109. `models.py` — модели

*Часть 9. Backend: разбор кода по файлам* · 109 из 213

```python
class Room(Base):
    __tablename__ = "rooms"

    id: Mapped[int] = mapped_column(primary_key=True)
    slug: Mapped[str] = mapped_column(String(60), unique=True, index=True)
    price_per_night: Mapped[int]
    amenities: Mapped[list[str]] = mapped_column(JSON)
    is_available: Mapped[bool] = mapped_column(default=True)
```

- `__tablename__` — имя таблицы. `Mapped[int]` — тип столбца и то, что он `NOT NULL`; `Mapped[str | None]` — допускает `NULL`.
- `mapped_column(...)` — уточнения: `primary_key`, `unique`, `index`, `default`, `ForeignKey("rooms.id", ondelete="CASCADE")`.
- `relationship()` — связь на уровне объектов: `booking.room` вернёт объект `Room`. `back_populates="booking"` — двусторонняя связь (`booking.events` ↔ `event.booking`).
- `server_default=func.now()` — значение по умолчанию ставит сама база (`now()`).
- `StrEnum` (`BookingStatus`, `Actor`, `UserRole`, `CrmStatus`, `PromoKind`, `OrderStatus`…) — перечисления, значения которых — строки; в базе лежит строка, в коде — именованная константа.
- Комментарий над `Booking`: `EXCLUDE` и `CHECK` описаны в миграциях, потому что моделью SQLAlchemy `EXCLUDE` по `daterange` не выражается.

Статусы брони: `pending` (на рассмотрении), `confirmed`, `declined` (отклонена отелем), `cancelled` (отменена).
Акторы: `system` (движок правил), `admin`, `guest`.

---

**Далее:** [110. `schemas.py` — схемы Pydantic](110-schemas-py-shemy-pydantic.md) →

← [108](108-database-py-podklyuchenie.md) · [оглавление](README.md)
