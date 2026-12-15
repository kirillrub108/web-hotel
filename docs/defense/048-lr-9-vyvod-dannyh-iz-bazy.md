# 048. ЛР 9. Вывод данных из базы

*Часть 3. Теория по лабораторным (Django)* · 48 из 213

```python
def product_detail_view(request):
    obj = Product.objects.all()                    # все записи
    return render(request, "product/detail.html", {"my_obj": obj})

def product_detail_1_view(request, id):
    obj_1 = Product.objects.get(id=id)             # одна запись по id из адреса
    return render(request, "product/detail_product.html", {"my_obj_1": obj_1})
```

---

**Далее:** [049. ЛР 9: запросы ORM](049-lr-9-zaprosy-orm.md) →

← [047](047-lr-8-voprosy.md) · [оглавление](README.md)
