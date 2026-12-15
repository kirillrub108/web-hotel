# 054. ЛР 11. Редактирование, удаление, Bootstrap, обобщённые представления

*Часть 3. Теория по лабораторным (Django)* · 54 из 213

- **Bootstrap** — CSS-фреймворк: готовые классы (`nav`, `table`, `container`, `row`, `col-sm-2`). Подключается ссылками на CDN в `base.html`.
- **Удаление:**

```python
def product_delete_view(request, id):
    obj_2 = Product.objects.get(id=id)
    obj_2.delete()
    return redirect(reverse('product_detail'))    # перенаправление по имени маршрута
```

- **Редактирование:** при GET показать форму с текущими значениями, при POST — записать новые и сохранить (`get_product.save()`), затем `HttpResponseRedirect`.

---

**Далее:** [055. ЛР 11: обобщённые представления](055-lr-11-obobschennye-predstavleniya.md) →

← [053](053-lr-10-voprosy.md) · [оглавление](README.md)
