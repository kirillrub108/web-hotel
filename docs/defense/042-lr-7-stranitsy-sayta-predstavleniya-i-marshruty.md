# 042. ЛР 7. Страницы сайта: представления и маршруты

*Часть 3. Теория по лабораторным (Django)* · 42 из 213

**Представление (view)** — функция (или класс), которая принимает запрос (`request`) и возвращает ответ.

```python
# pages/views.py
def home_view(request, *args, **kwargs):
    print(request.user)                       # кто прислал запрос
    return HttpResponse("<h1>Hello, world!</h1>")

# WebApp1/urls.py
urlpatterns = [
    path('admin/', admin.site.urls),
    path('', index_view, name='home'),
    path('contact/', views.contact_view),
    path('detail_product/<int:id>', product_detail_1_view),   # параметр в адресе
]
```

---

**Далее:** [043. ЛР 7: как работает маршрутизация](043-lr-7-kak-rabotaet-marshrutizatsiya.md) →

← [041](041-lr-6-voprosy.md) · [оглавление](README.md)
