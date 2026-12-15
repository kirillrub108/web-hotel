# 110. `schemas.py` — схемы Pydantic

*Часть 9. Backend: разбор кода по файлам* · 110 из 213

**Схема** — класс-наследник `BaseModel`, описывающий форму данных. Входные схемы (`...In`, `...Create`) проверяют тело
запроса; выходные (`...Out`) определяют, какие поля уйдут клиенту.

```python
class StayIn(BaseModel):
    check_in: date
    check_out: date
    guests: int = Field(ge=1, le=20)
    promo_code: str | None = Field(default=None, max_length=32)

    @model_validator(mode="after")
    def check_dates(self) -> "StayIn":
        today = hotel_time.hotel_today()
        if self.check_in < today:
            raise ValueError("Дата заезда не может быть в прошлом")
        ...
        return self

class BookingCreate(StayIn):          # наследует даты и гостей, добавляет своё
    room_id: int
    guest_name: str = Field(min_length=2, max_length=120)
    phone: str = Field(max_length=40)
    comment: str | None = Field(default=None, max_length=1000)
```

---

**Далее:** [111. schemas.py: приёмы Pydantic](111-schemas-py-priemy-pydantic.md) →

← [109](109-models-py-modeli.md) · [оглавление](README.md)
