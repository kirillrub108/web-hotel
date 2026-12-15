# 211. Запуск: полезные команды

*Часть 18. Чек-лист перед защитой* · 211 из 213

Логи backend (в том числе письма со ссылками подтверждения):

```bash
docker compose logs backend
```

Тесты:

```bash
docker compose exec backend pytest
```

Сбросить демо-данные (удалит базу; следующий запуск создаст её заново):

```bash
docker compose down -v
```

---

**Далее:** [212. Если что-то пошло не так на защите](212-esli-chto-to-poshlo-ne-tak-na-zaschite.md) →

← [210](210-zapusk.md) · [оглавление](README.md)
