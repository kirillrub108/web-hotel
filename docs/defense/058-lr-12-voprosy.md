# 058. ЛР 12: вопросы

*Часть 3. Теория по лабораторным (Django)* · 58 из 213

Вопросы:

- **Аутентификация vs авторизация?** Первая — «кто ты» (логин и пароль), вторая — «что тебе можно» (права, группы, флаги).
- **Аналог в курсовой:** `django.contrib.auth` ↔ свои модули [routers/auth.py](../../backend/app/routers/auth.py), [sessions.py](../../backend/app/sessions.py), [passwords.py](../../backend/app/passwords.py). `is_superuser`/`is_staff` ↔ поле `users.role` (`guest`/`admin`). `is_authenticated` ↔ `require_user`. `LOGIN_REDIRECT_URL` и `next` ↔ функция `nextPath` в [login.vue](../../frontend/app/pages/login.vue). PBKDF2 ↔ Argon2id.

---

**Далее:** [059. ЛР 13. Расширение проекта: «мои заказы»](059-lr-13-rasshirenie-proekta-moi-zakazy.md) →

← [057](057-lr-12-autentifikatsiya-i-avtorizatsiya.md) · [оглавление](README.md)
