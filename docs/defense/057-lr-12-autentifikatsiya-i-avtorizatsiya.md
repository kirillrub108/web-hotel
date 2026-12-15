# 057. ЛР 12. Аутентификация и авторизация

*Часть 3. Теория по лабораторным (Django)* · 57 из 213

- Встроенное приложение `django.contrib.auth`: модели `User`, `Group`, `Permission`; таблицы создаются первой `migrate`.
- **Группа** — набор прав; пользователь получает права своих групп.
- Флаги пользователя: `is_active` (может входить), `is_staff` (доступ в админку), `is_superuser` (все права).
- Подключение готовых маршрутов входа/выхода/смены пароля:

```python
path('accounts/', include('django.contrib.auth.urls'))   # /accounts/login/, /accounts/logout/ ...
```

Django даёт маршруты, представления и формы, но **не шаблоны** — их создают сами: `templates/registration/login.html`, `logged_out.html`.

- `LOGIN_REDIRECT_URL = '/'` — куда отправить после входа (по умолчанию `/accounts/profile/`, которой нет → 404).
- В шаблоне: `{% if user.is_authenticated %}`, `{{ user.get_username }}`, `{% if user.is_superuser %}`.
- Параметр `next` — адрес, куда вернуть после входа.
- Пароли Django хранит хэшем PBKDF2 с солью (строка вида `pbkdf2_sha256$...`).

---

**Далее:** [058. ЛР 12: вопросы](058-lr-12-voprosy.md) →

← [056](056-lr-11-voprosy.md) · [оглавление](README.md)
