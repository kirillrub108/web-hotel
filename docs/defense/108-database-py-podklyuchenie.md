# 108. `database.py` — подключение

*Часть 9. Backend: разбор кода по файлам* · 108 из 213

```python
engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False)

class Base(DeclarativeBase):
    pass

def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

- `DATABASE_URL` — строка подключения: `postgresql+psycopg://пользователь:пароль@хост:порт/база`.
- `engine` — пул соединений с базой. `pool_pre_ping=True` — перед использованием соединение проверяется (если база перезапускалась, мёртвое соединение заменится).
- `SessionLocal` — фабрика **сессий**. Сессия SQLAlchemy — «рабочая область» одной транзакции: копит изменения объектов и отправляет их в базу. (Не путать с сессией входа пользователя!)
- `autoflush=False` — изменения уходят в базу только по явному `flush()`/`commit()`: порядок запросов предсказуем.
- `Base` — базовый класс моделей; хранит описание всех таблиц (`Base.metadata`).
- `get_db` — **зависимость-генератор**: до `yield` — открыть сессию, после — гарантированно закрыть (`finally`), даже при ошибке. FastAPI вызывает её на каждый запрос: `db: Session = Depends(get_db)`.

**Dependency Injection (внедрение зависимостей)** — обработчик не создаёт сессию сам, а объявляет, что она ему нужна;
фреймворк подставляет. В тестах зависимость подменяется (`app.dependency_overrides[get_db]`).

---

**Далее:** [109. `models.py` — модели](109-models-py-modeli.md) →

← [107](107-main-py-tochka-vhoda.md) · [оглавление](README.md)
