# 120. `booking_rules.py` — правила без базы

*Часть 9. Backend: разбор кода по файлам* · 120 из 213

**Цена:**

```python
def calculate_price(price_per_night, check_in, check_out, promo=None) -> Price:
    nights = (check_out - check_in).days
    subtotal = nights * price_per_night
    discount = promo_discount(promo, subtotal) if promo else 0
    return Price(nights, price_per_night, subtotal, discount, subtotal - discount)

def promo_discount(promo, subtotal) -> int:
    if promo.kind == PromoKind.PERCENT:
        return min(subtotal * promo.value // 100, subtotal * PROMO_MAX_PERCENT // 100)   # не больше 50 %
    return min(promo.value, subtotal)                                                    # не больше стоимости
```

Одна функция считает цену и для котировки в форме, и при создании брони — суммы всегда совпадают.
`//` — целочисленное деление: рубли без копеек.

---

**Далее:** [121. booking_rules.py: промокод и авто-решение (код)](121-booking-rules-py-promokod-i-avto-reshenie-kod.md) →

← [119](119-hotel-time-py-vremya-otelya.md) · [оглавление](README.md)
