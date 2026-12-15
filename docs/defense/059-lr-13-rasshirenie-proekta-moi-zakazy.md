# 059. ЛР 13. Расширение проекта: «мои заказы»

*Часть 3. Теория по лабораторным (Django)* · 59 из 213

```python
class ProductInstance(models.Model):
    customer = models.ForeignKey(User, on_delete=models.SET_NULL, blank=True, null=True)

class LoanedProductByUserListView(LoginRequiredMixin, generic.ListView):
    model = ProductInstance
    template_name = 'product/productinstance_list_customer_user.html'
    paginate_by = 10
    def get_queryset(self):
        return ProductInstance.objects.filter(customer=self.request.user) \
                                      .filter(status_id__exact=2).order_by('due_back')
```

- Связь с `User` — так запись «принадлежит» пользователю.
- `LoginRequiredMixin` — примесь: неавторизованного перенаправляет на страницу входа. Для функций — декоратор `@login_required`.
- `get_queryset` переопределяют, чтобы показывать **только свои** записи: фильтр по `self.request.user`.
- `paginate_by` — постраничный вывод.
- `{% if user.is_staff %}` — пункт «Все заказы» виден только персоналу.

---

**Далее:** [060. ЛР 13: вопросы](060-lr-13-voprosy.md) →

← [058](058-lr-12-voprosy.md) · [оглавление](README.md)
