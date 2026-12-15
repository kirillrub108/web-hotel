# 157. Docker с нуля: docker-compose.yml

*Часть 13. Инфраструктура: Docker, настройки, миграции, сид* · 157 из 213

[docker-compose.yml](../../docker-compose.yml) — что означает каждая секция:

| Ключ | Смысл | Пример |
|---|---|---|
| `image` | Готовый образ | `postgres:16-alpine` |
| `build` | Собрать образ из Dockerfile | `./backend` |
| `environment` | Переменные окружения; `${VAR:-значение}` — взять из `.env` или значение по умолчанию | `PASSWORD_MIN_LENGTH: ${PASSWORD_MIN_LENGTH:-15}` |
| `ports` | `хост:контейнер` | `"127.0.0.1:8000:8000"` — только с этой машины |
| `volumes` | Тома и bind-mount | `db-data:/var/lib/postgresql/data`, `./backend:/app` |
| `depends_on` | Порядок запуска; `condition: service_healthy` — ждать готовности | backend ждёт db |
| `healthcheck` | Команда проверки готовности | `pg_isready -h 127.0.0.1 ...` |
| `command` | Команда запуска (заменяет `CMD`) | миграции → сид → uvicorn |

- `./backend:/app` — код с хоста виден в контейнере: правка файла сразу подхватывается.
- `/app/node_modules` (анонимный том у frontend) — чтобы bind-mount папки с хоста не затёр `node_modules`, установленные в образе.
- `WATCH_POLLING=true` — на Windows bind-mount не передаёт события изменения файлов, dev-сервер опрашивает их сам.

---

**Далее:** [158. Docker с нуля: команды](158-docker-s-nulya-komandy.md) →

← [156](156-docker-s-nulya-dockerfile.md) · [оглавление](README.md)
