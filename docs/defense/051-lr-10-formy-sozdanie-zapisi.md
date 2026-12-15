# 051. ЛР 10. Формы: создание записи

*Часть 3. Теория по лабораторным (Django)* · 51 из 213

```python
# products/forms.py
class ProductForm(forms.Form):
    title = forms.CharField(required=True, label="Название *",
                            widget=forms.TextInput(attrs={"placeholder": "Название продукта"}))
    description = forms.CharField(required=True, label="Описание *",
                                  widget=forms.Textarea(attrs={"rows": 5, "cols": 25}))

# products/views.py
def product_create_view(request):
    form = ProductForm()
    if request.method == "POST":
        form = ProductForm(request.POST)
        if form.is_valid():                              # проверка данных
            Product.objects.create(**form.cleaned_data)  # ** раскрывает словарь в именованные аргументы
    form = ProductForm()                                 # очистить форму
    return render(request, "product/product_create.html", {"form": form})
```

```html
<form action="." method="POST"> {% csrf_token %}
    {{ form.as_p }}
    <input type="submit" value="Сохранить"/>
</form>
```

---

**Далее:** [052. ЛР 10: как работает форма](052-lr-10-kak-rabotaet-forma.md) →

← [050](050-lr-9-voprosy.md) · [оглавление](README.md)
