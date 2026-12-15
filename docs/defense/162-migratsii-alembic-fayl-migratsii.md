# 162. Миграции Alembic: файл миграции

*Часть 13. Инфраструктура: Docker, настройки, миграции, сид* · 162 из 213

Устройство файла миграции:

```python
revision: str = "0003"
down_revision: str | None = "0002"      # предыдущая миграция — так строится цепочка

def upgrade() -> None: ...              # применить
def downgrade() -> None: ...            # откатить
```

- Alembic хранит номер текущей версии в таблице `alembic_version` и применяет только недостающие миграции.
- [migrations/env.py](../../backend/migrations/env.py) импортирует модели, чтобы Alembic знал целевую схему (`Base.metadata`).

---

**Далее:** [163. Миграции Alembic: Django и Alembic](163-migratsii-alembic-django-i-alembic.md) →

← [161](161-migratsii-alembic.md) · [оглавление](README.md)
