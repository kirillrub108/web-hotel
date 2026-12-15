# 075. Тот же приём — в двух фреймворках

*Часть 4. Мост: Django ↔ курсовая* · 75 из 213

Вывести список с фильтром:

```python
# Django (ЛР 9, 13)
def product_list(request):
    products = Product.objects.filter(company_id=1).order_by('title')
    return render(request, 'products/product_list.html', {'products': products})
```

```python
# FastAPI (курсовая, routers/rooms.py)
@router.get("", response_model=list[RoomOut])
def list_rooms(capacity: int | None = Query(default=None, ge=1), db: Session = Depends(get_db)) -> list[Room]:
    query = select(Room).order_by(Room.price_per_night)
    if capacity is not None:
        query = query.where(Room.capacity >= capacity)
    return list(db.scalars(query))
```

Разница: Django возвращает **HTML** (шаблон + контекст), FastAPI — **JSON** (список объектов по схеме `RoomOut`),
а HTML из него собирает Vue ([rooms/index.vue](../../frontend/app/pages/rooms/index.vue)).

---

**Далее:** [076. Структура записки](076-struktura-zapiski.md) →

← [074](074-pochemu-ne-django-gotovyy-otvet.md) · [оглавление](README.md)
