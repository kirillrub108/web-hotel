# 049. ЛР 9: запросы ORM

*Часть 3. Теория по лабораторным (Django)* · 49 из 213

Запросы ORM (QuerySet):

| Метод | Что возвращает |
|---|---|
| `Product.objects.all()` | Все записи |
| `.filter(status_id__exact=2)` | Записи по условию |
| `.get(id=1)` | Ровно одну запись; если нет — исключение `DoesNotExist` |
| `.count()` | Количество |
| `.order_by('-due_back')` | Сортировка (минус — по убыванию) |
| `.create(...)`, `obj.save()`, `obj.delete()` | Создать, сохранить, удалить |

Лукапы через двойное подчёркивание: `title__startswith`, `id__in`, `status_id__exact`.
Фильтр шаблона `truncatechars:N` обрезает длинный текст.

---

**Далее:** [050. ЛР 9: вопросы](050-lr-9-voprosy.md) →

← [048](048-lr-9-vyvod-dannyh-iz-bazy.md) · [оглавление](README.md)
