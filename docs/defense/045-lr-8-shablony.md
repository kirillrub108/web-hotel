# 045. ЛР 8. Шаблоны

*Часть 3. Теория по лабораторным (Django)* · 45 из 213

```python
def contact_view(request, *args, **kwargs):
    context = {"my_text": "текст", "my_number": 1860681, "my_list": [1, 2, 3]}
    return render(request, "contact.html", context)
```

- `render(request, имя_шаблона, контекст)` — соединяет HTML-шаблон с данными и возвращает готовую страницу.
- Чтобы Django нашёл шаблоны: `TEMPLATES['DIRS'] = [BASE_DIR / "templates"]`. Иначе — ошибка `TemplateDoesNotExist`.
- **Контекст** — словарь данных, доступных в шаблоне.

---

**Далее:** [046. ЛР 8: язык шаблонов](046-lr-8-yazyk-shablonov.md) →

← [044](044-lr-7-voprosy.md) · [оглавление](README.md)
