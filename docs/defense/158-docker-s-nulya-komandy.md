# 158. Docker с нуля: команды

*Часть 13. Инфраструктура: Docker, настройки, миграции, сид* · 158 из 213

Команды:

```bash
docker compose up --build
```

```bash
docker compose logs backend
```

```bash
docker compose exec backend pytest
```

```bash
docker compose down
```

```bash
docker compose down -v
```

`down` останавливает и удаляет контейнеры, **том с базой остаётся**. `down -v` удаляет и том — данные пропадут,
при следующем запуске сид создаст их заново.

---

**Далее:** [159. Настройки](159-nastroyki.md) →

← [157](157-docker-s-nulya-docker-compose-yml.md) · [оглавление](README.md)
