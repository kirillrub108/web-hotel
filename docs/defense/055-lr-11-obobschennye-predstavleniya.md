# 055. ЛР 11: обобщённые представления

*Часть 3. Теория по лабораторным (Django)* · 55 из 213

- **Обобщённое представление (generic view)** — готовый класс под типовую задачу:

```python
class CompanyView(generic.ListView):
    model = Company
# urls.py
re_path('company_list/', CompanyView.as_view(), name='company')
```

`ListView` сам делает запрос `Company.objects.all()`, ищет шаблон `products/company_list.html`
(`приложение/модель_list.html`) и кладёт данные в `object_list` (и `company_list`).
Другие обобщённые классы: `DetailView`, `CreateView`, `UpdateView`, `DeleteView`.

- `path` — простые шаблоны адресов; `re_path` — адрес как регулярное выражение.
- **Паттерн Post/Redirect/Get:** после успешного POST делают редирект, чтобы обновление страницы не отправило форму повторно.

---

**Далее:** [056. ЛР 11: вопросы](056-lr-11-voprosy.md) →

← [054](054-lr-11-redaktirovanie-udalenie-bootstrap-obobschenn.md) · [оглавление](README.md)
