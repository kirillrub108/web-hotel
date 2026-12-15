# 094. Слои backend

*Часть 7. Архитектура и путь запроса* · 94 из 213

```text
routers/*.py        ← HTTP: принять запрос, проверить права, вызвать логику, закоммитить, вернуть ответ
   │
schemas.py          ← Pydantic: форма входных и выходных данных, валидация
   │
booking_lifecycle, booking_rules, promos, crm, room_service, housekeeping   ← бизнес-правила
   │
models.py           ← таблицы (SQLAlchemy)
   │
database.py         ← подключение и сессия
```

---

**Далее:** [095. Слои backend: соглашения](095-sloi-backend-soglasheniya.md) →

← [093](093-put-zaprosa-deystvie-v-brauzere.md) · [оглавление](README.md)
