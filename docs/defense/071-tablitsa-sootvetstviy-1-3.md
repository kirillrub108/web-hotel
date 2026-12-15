# 071. Таблица соответствий (1/3)

*Часть 4. Мост: Django ↔ курсовая* · 71 из 213

| В лабораторных (Django) | В курсовой | Файл |
|---|---|---|
| `venv`, `pip install` | Docker-образ, `requirements.txt`, `package.json` | [Dockerfile](../../backend/Dockerfile) |
| `python manage.py runserver` | `uvicorn app.main:app --reload` | [docker-compose.yml](../../docker-compose.yml) |
| `settings.py` | Переменные окружения | [.env.example](../../.env.example) |
| `INSTALLED_APPS`, приложения | Роутеры и модули | [main.py](../../backend/app/main.py) |
| `models.py` (Django ORM) | `models.py` (SQLAlchemy 2.0) | [models.py](../../backend/app/models.py) |
| `makemigrations` | `alembic revision --autogenerate` | [migrations/](../../backend/migrations/versions/) |
| `migrate` | `alembic upgrade head` | — |
| `createsuperuser` | `create_admin` в сиде | [seed.py](../../backend/seed.py) |
| `urls.py`, `path()` | `APIRouter`, `@router.get/post/patch/delete` | [routers/](../../backend/app/routers/) |
| Представление (view) | Функция-обработчик запроса | [routers/bookings.py](../../backend/app/routers/bookings.py) |

---

**Далее:** [072. Таблица соответствий (2/3)](072-tablitsa-sootvetstviy-2-3.md) →

← [070](070-lr-17-voprosy.md) · [оглавление](README.md)
