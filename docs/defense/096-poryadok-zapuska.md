# 096. Порядок запуска

*Часть 7. Архитектура и путь запроса* · 96 из 213

Команда контейнера `backend`:

```bash
alembic upgrade head && python seed.py && uvicorn app.main:app --reload --host 0.0.0.0
```

1. `db` стартует; `healthcheck` (`pg_isready -h 127.0.0.1`) ждёт готовности по TCP.
2. `backend` стартует только после `service_healthy` (`depends_on.condition`).
3. `alembic upgrade head` — применяет миграции (создаёт схему).
4. `python seed.py` — справочники, администратор, демо-данные (если `SEED_DEMO=true`). Повторный запуск ничего не дублирует.
5. `uvicorn` поднимает API. `&&` — следующий шаг выполняется, только если предыдущий успешен.
6. `frontend` стартует после `backend`.

- **Зачем `-h 127.0.0.1` в healthcheck?** Через unix-сокет `pg_isready` отвечает «готово» ещё во время первичной инициализации, когда база не создана; миграции упали бы.
- **Что если `ADMIN_PASSWORD` слабый?** Сид завершится с `SystemExit`, цепочка `&&` оборвётся, Uvicorn не стартует — это видно в логах.

---

**Далее:** [097. Одиннадцать таблиц](097-odinnadtsat-tablits.md) →

← [095](095-sloi-backend-soglasheniya.md) · [оглавление](README.md)
