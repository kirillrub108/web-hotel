# 039. ЛР 6. Связи между таблицами

*Часть 3. Теория по лабораторным (Django)* · 39 из 213

```python
class Company(models.Model):
    name = models.CharField(max_length=120)

class Product(models.Model):
    company = models.ForeignKey(Company, on_delete=models.CASCADE, blank=True, null=True)

class ProductInstance(models.Model):          # конкретный экземпляр товара
    product = models.ForeignKey('Product', on_delete=models.CASCADE, blank=True, null=True)
    status = models.ForeignKey('Status', on_delete=models.CASCADE, blank=True, null=True)
```

- `ForeignKey` — связь **один-ко-многим**: у одной компании много продуктов. В базе появляется столбец `company_id`, в коде работают с полем `company`.
- Получить связанные данные: `Product.objects.get(id=1).company.name`.

---

**Далее:** [040. ЛР 6: on_delete и виды связей](040-lr-6-on-delete-i-vidy-svyazey.md) →

← [038](038-lr-5-voprosy.md) · [оглавление](README.md)
