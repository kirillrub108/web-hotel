# 066. ЛР 16. Интернет-магазин и сессии

*Часть 3. Теория по лабораторным (Django)* · 66 из 213

- **Pillow** — библиотека обработки изображений; нужна для `ImageField`.
- `ImageField(upload_to='images/')` — в базе хранится путь, сам файл — в `MEDIA_ROOT/images/`.
- **Статика и медиа:** статические файлы (`STATIC_URL`) — часть проекта (CSS, иконки); медиа (`MEDIA_URL`, `MEDIA_ROOT`) — загруженное пользователями.

```python
MEDIA_URL = '/media/'
MEDIA_ROOT = Path.joinpath(BASE_DIR, "media")
# urls.py — только для сервера разработки
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
```

- `SlugField` — человекочитаемая часть адреса; `get_absolute_url()` + `reverse()` — канонический адрес объекта.
- `include('products.urls')` — у приложения свой `urls.py`, корневой его подключает.
- **Сессии Django:** `SessionMiddleware` + приложение `django.contrib.sessions`. Данные сессии лежат в таблице `django_session`, в cookie `sessionid` — только идентификатор. Доступ — `request.session` (ведёт себя как словарь).
- Корзина хранится **в сессии**, а не в базе: работает и для невошедшего пользователя. Ключ — `CART_SESSION_ID = 'cart'`.

---

**Далее:** [067. ЛР 16: вопросы](067-lr-16-voprosy.md) →

← [065](065-lr-15-voprosy.md) · [оглавление](README.md)
