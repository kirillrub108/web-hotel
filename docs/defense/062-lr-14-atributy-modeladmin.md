# 062. ЛР 14: атрибуты ModelAdmin

*Часть 3. Теория по лабораторным (Django)* · 62 из 213

| Атрибут `ModelAdmin` | Что делает |
|---|---|
| `list_display` | Колонки в списке |
| `list_filter` | Боковые фильтры |
| `search_fields` | Строка поиска |
| `fields` / `fieldsets` | Порядок полей и разбиение формы на секции |
| `inlines` | Связанные записи: `TabularInline` (таблицей), `StackedInline` (блоками) |
| `prepopulated_fields` | Автозаполнение одного поля из другого |

- **Агрегатные функции:** `Count`, `Sum`, `Avg`, `Max`, `Min`. `aggregate()` — одно значение на весь набор; `annotate()` — значение для каждой строки.

---

**Далее:** [063. ЛР 15. Регистрация пользователя](063-lr-15-registratsiya-polzovatelya.md) →

← [061](061-lr-14-nastroyka-admin-paneli.md) · [оглавление](README.md)
