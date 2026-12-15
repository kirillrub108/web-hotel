# 106. Backend: разбор кода по файлам

*Часть 9. Backend: разбор кода по файлам* · 106 из 213

Структура каталога `backend/`:

```text
backend/
├── app/
│   ├── main.py               точка входа: создание приложения, подключение роутеров
│   ├── database.py           подключение к БД, сессия
│   ├── models.py             11 моделей SQLAlchemy и перечисления
│   ├── schemas.py            схемы Pydantic (вход и выход API)
│   ├── security.py           токены, ограничение частоты запросов
│   ├── sessions.py           сессии входа, зависимости проверки прав
│   ├── passwords.py          политика паролей, Argon2
│   ├── hotel_time.py         время в часовом поясе отеля
│   ├── booking_rules.py      правила без БД: цена, промокод, авто-решение
│   ├── booking_lifecycle.py  жизненный цикл брони, единственная функция перехода
│   ├── promos.py             поиск и занятость промокодов
│   ├── crm.py                показатели клиентов одним запросом
│   ├── room_service.py       заказы услуг
│   ├── housekeeping.py       расписание уборок
│   ├── mail.py               отправка писем
│   ├── mail_templates.py     тексты писем
│   └── routers/              10 роутеров: hotel, rooms, services, bookings, auth, account,
│                             admin, admin_crm, admin_rooms, admin_services
├── migrations/versions/      5 миграций Alembic
├── tests/                    10 файлов тестов
├── conftest.py               фикстуры pytest
├── seed.py                   начальные данные
├── requirements.txt          зависимости
└── Dockerfile
```

---

**Далее:** [107. `main.py` — точка входа](107-main-py-tochka-vhoda.md) →

← [105](105-tipy-dannyh-postgresql-v-proekte.md) · [оглавление](README.md)
