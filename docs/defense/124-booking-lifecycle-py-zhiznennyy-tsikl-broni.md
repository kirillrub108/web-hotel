# 124. `booking_lifecycle.py` — жизненный цикл брони

*Часть 9. Backend: разбор кода по файлам* · 124 из 213

**Таблица переходов** (конечный автомат):

```python
TRANSITIONS = {
    (None, PENDING):        {GUEST},            # создание заявки
    (PENDING, CONFIRMED):   {SYSTEM, ADMIN},
    (PENDING, DECLINED):    {SYSTEM, ADMIN},
    (PENDING, CANCELLED):   {GUEST, ADMIN},
    (CONFIRMED, CANCELLED): {GUEST, ADMIN},
}
```

```text
            ┌──► confirmed ──► cancelled
(нет) ──► pending ──► declined
            └──► cancelled
```

Ключ словаря — пара «из какого статуса, в какой»; значение — кто имеет право. Перехода нет в таблице → 409.
`declined` и `cancelled` — конечные: вернуть бронь нельзя, нужна новая.

---

**Далее:** [125. booking_lifecycle.py: change_status по шагам](125-booking-lifecycle-py-change-status-po-shagam.md) →

← [123](123-booking-rules-py-otobrazhaemyy-status-i-segment.md) · [оглавление](README.md)
