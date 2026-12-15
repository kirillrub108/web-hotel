# 063. ЛР 15. Регистрация пользователя

*Часть 3. Теория по лабораторным (Django)* · 63 из 213

Вопросы:

- **Аналог в курсовой:** готовой админки у FastAPI нет — она написана вручную: страницы [pages/admin/](../../frontend/app/pages/admin/) + роутеры `/api/admin/*`. `list_filter` ↔ вкладки по статусу (`?status=pending`); `search_fields` ↔ поиск клиентов ([crm.py](../../backend/app/crm.py), `search_condition`); `show_count` с `Count` ↔ `func.count()` в `client_select`, `promo_select`, `orders_count`; `fieldsets` ↔ диалоги-формы (`PromoFormDialog.vue`).

```python
# forms.py
class RegistrForm(UserCreationForm):                 # наследник стандартной формы
    email = forms.EmailField(max_length=254)
    first_name = forms.CharField(required=True, label="Ваше имя")
    last_name = forms.CharField(required=True, label="Ваша фамилия")
    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email', 'username', 'password1', 'password2')

# views.py
def registrat(request):
    data = {}
    if request.method == 'POST':
        form = RegistrForm(request.POST)
        if form.is_valid():
            form.save()                               # создаёт пользователя, пароль хэшируется
            return render(request, 'registration/registration_out.html', data)
    else:
        form = RegistrForm()
    data['form'] = form
    return render(request, 'registration/registration.html', data)
```

---

**Далее:** [064. ЛР 15: как устроена регистрация](064-lr-15-kak-ustroena-registratsiya.md) →

← [062](062-lr-14-atributy-modeladmin.md) · [оглавление](README.md)
