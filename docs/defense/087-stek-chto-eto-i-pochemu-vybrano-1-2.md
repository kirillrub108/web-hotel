# 087. Стек: что это и почему выбрано (1/2)

*Часть 6. Стек: что это и почему выбрано* · 87 из 213

| Технология | Что это | Зачем в проекте | Альтернативы |
|---|---|---|---|
| **Python 3.12** | Язык программирования | Серверная часть; аннотации типов | Node.js, PHP, Java, Go |
| **FastAPI 0.115.6** | Web-фреймворк для API | 10 роутеров, зависимости (`Depends`), автодокументация | Django REST Framework, Flask |
| **Uvicorn 0.34.0** | ASGI-сервер | Запускает приложение FastAPI | Gunicorn, Hypercorn |
| **Pydantic 2.10.4** | Валидация и сериализация по аннотациям типов | Схемы запросов и ответов | Формы Django, marshmallow |
| **SQLAlchemy 2.0.36** | ORM | Модели и запросы | Django ORM, Peewee |
| **psycopg 3.2.3** | Драйвер PostgreSQL | Соединение Python ↔ PostgreSQL | psycopg2, asyncpg |
| **Alembic 1.20.0** | Миграции для SQLAlchemy | 5 миграций схемы | Миграции Django |
| **PostgreSQL 16** | Реляционная СУБД | Хранение данных; `daterange`, `EXCLUDE`, массивы | SQLite, MySQL |
| **argon2-cffi 25.1.0** | Хэширование паролей Argon2id | Хранение паролей | bcrypt, PBKDF2 |
| **zxcvbn 4.5.0** | Оценка стойкости пароля | Отсев предсказуемых паролей | Правила «цифра + заглавная» |

---

**Далее:** [088. Стек: что это и почему выбрано (2/2)](088-stek-chto-eto-i-pochemu-vybrano-2-2.md) →

← [086](086-2-3-diagrammy-uml-diagrammy-v-zapiske.md) · [оглавление](README.md)
