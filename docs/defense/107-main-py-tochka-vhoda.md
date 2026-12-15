# 107. `main.py` — точка входа

*Часть 9. Backend: разбор кода по файлам* · 107 из 213

```python
app = FastAPI(title="API гостиницы Kivana", ...)
app.include_router(hotel.router)
app.include_router(rooms.router)
...
@app.get("/api/health", tags=["health"])
def health() -> dict[str, str]:
    return {"status": "ok"}
```

- `FastAPI(...)` создаёт объект приложения; его имя указано в команде запуска `uvicorn app.main:app` (модуль `app.main`, переменная `app`).
- `include_router` подключает группу маршрутов — как `include('products.urls')` в Django.
- `@app.get("/api/health")` — **декоратор** связывает адрес и метод с функцией. `/api/health` — проверка, что сервер жив.
- `logging.basicConfig` — письма в режиме `console` попадают в тот же лог, что и Uvicorn.

---

**Далее:** [108. `database.py` — подключение](108-database-py-podklyuchenie.md) →

← [106](106-backend-razbor-koda-po-faylam.md) · [оглавление](README.md)
