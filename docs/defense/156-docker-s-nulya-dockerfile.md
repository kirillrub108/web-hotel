# 156. Docker с нуля: Dockerfile

*Часть 13. Инфраструктура: Docker, настройки, миграции, сид* · 156 из 213

[backend/Dockerfile](../../backend/Dockerfile):

```dockerfile
FROM python:3.12-slim                                # базовый образ
WORKDIR /app                                         # рабочая папка
COPY requirements.txt .                              # сначала только список зависимостей
RUN pip install --no-cache-dir -r requirements.txt   # установка (слой кэшируется)
COPY . .                                             # затем код
CMD ["uvicorn", "app.main:app", "--reload", "--host", "0.0.0.0"]
```

- **Почему `requirements.txt` копируется отдельно?** Слои образа кэшируются. Если менялся только код, слой с установкой зависимостей берётся из кэша — пересборка занимает секунды.
- **Зачем `--host 0.0.0.0`?** Слушать все интерфейсы контейнера; с `127.0.0.1` сервер был бы недоступен снаружи контейнера.
- `--reload` — перезапуск при изменении кода (режим разработки).

---

**Далее:** [157. Docker с нуля: docker-compose.yml](157-docker-s-nulya-docker-compose-yml.md) →

← [155](155-docker-s-nulya.md) · [оглавление](README.md)
