# 163. Миграции Alembic: Django и Alembic

*Часть 13. Инфраструктура: Docker, настройки, миграции, сид* · 163 из 213

| Django | Alembic |
|---|---|
| `makemigrations` | `alembic revision --autogenerate -m "описание"` |
| `migrate` | `alembic upgrade head` |
| `migrate app 0002` | `alembic downgrade -1` |
| таблица `django_migrations` | таблица `alembic_version` |

- **Автогенерация не видит `CHECK` и `EXCLUDE`** — их пишут в миграции вручную (`op.create_check_constraint`, `op.execute("ALTER TABLE ...")`).
- **Добавил поле в модель, а в базе его нет?** Не создана или не применена миграция: модель — это описание, базу меняет только миграция.
- **Почему не `Base.metadata.create_all()`?** Он создаёт таблицы с нуля, но не умеет менять существующие и не хранит историю. Миграции дают версионирование и откат.

---

**Далее:** [164. Сид (`seed.py`)](164-sid-seed-py.md) →

← [162](162-migratsii-alembic-fayl-migratsii.md) · [оглавление](README.md)
