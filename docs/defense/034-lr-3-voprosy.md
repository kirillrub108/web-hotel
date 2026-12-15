# 034. ЛР 3: вопросы

*Часть 3. Теория по лабораторным (Django)* · 34 из 213

Вопросы:

- **Чем суперпользователь отличается от обычного?** `is_superuser = True`: все права без явной выдачи. `is_staff` — право входа в админку.
- **Аналог в курсовой:** первого администратора создаёт `create_admin` в [seed.py](../../backend/seed.py) из `ADMIN_EMAIL` и `ADMIN_PASSWORD` — это замена `createsuperuser`.

---

**Далее:** [035. ЛР 4. Приложение и модели](035-lr-4-prilozhenie-i-modeli.md) →

← [033](033-lr-3-vstroennye-prilozheniya.md) · [оглавление](README.md)
