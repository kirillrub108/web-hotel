# 111. schemas.py: приёмы Pydantic

*Часть 9. Backend: разбор кода по файлам* · 111 из 213

| Приём | Что делает | Пример |
|---|---|---|
| `Field(ge=1, le=20)` | Ограничения значения | Число гостей 1–20 |
| `@field_validator("phone")` | Проверка одного поля | В телефоне 10–15 цифр |
| `@model_validator(mode="after")` | Проверка нескольких полей вместе | Выезд позже заезда, не больше 30 ночей, не дальше 365 дней |
| `ConfigDict(from_attributes=True)` | Строить схему из объекта ORM | `RoomOut` из `Room` |
| `ConfigDict(str_strip_whitespace=True)` | Обрезать пробелы | `BookingCreate` |
| `@computed_field` | Вычисляемое поле ответа | `display_status`, `reasons`, `segment`, `can_cancel` |
| `Field(exclude=True)` | Поле читается, но в ответ не попадает | `reason_codes` в гостевых схемах |
| `Annotated[str, BeforeValidator(...)]` | Преобразование до проверки | `Email`: обрезать и привести к нижнему регистру |
| Наследование схем | Общие поля в базовой схеме | `AdminBookingOut(GuestBookingOut)` добавляет поля для админа |

---

**Далее:** [112. schemas.py: правила схем](112-schemas-py-pravila-shem.md) →

← [110](110-schemas-py-shemy-pydantic.md) · [оглавление](README.md)
