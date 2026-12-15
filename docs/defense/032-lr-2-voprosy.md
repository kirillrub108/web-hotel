# 032. ЛР 2: вопросы

*Часть 3. Теория по лабораторным (Django)* · 32 из 213

Вопросы:

- **Как сменить СУБД?** Поменять `DATABASES` (`ENGINE`, имя, пользователь, пароль, хост). Код моделей не меняется — в этом смысл ORM.
- **Почему нельзя оставлять `DEBUG = True`?** Страница ошибки раскрывает код, настройки и пути.
- **Аналог в курсовой:** настроек-файла нет, всё читается из переменных окружения (`os.getenv`) с значениями по умолчанию в [docker-compose.yml](../../docker-compose.yml) и [.env.example](../../.env.example). `DATABASES` ↔ `DATABASE_URL`; `AUTH_PASSWORD_VALIDATORS` ↔ [passwords.py](../../backend/app/passwords.py); `INSTALLED_APPS` ↔ `app.include_router(...)` в [main.py](../../backend/app/main.py).

---

**Далее:** [033. ЛР 3. Встроенные приложения](033-lr-3-vstroennye-prilozheniya.md) →

← [031](031-lr-2-nastroyki-proekta-settings-py.md) · [оглавление](README.md)
