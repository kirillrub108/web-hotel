# 168. Тестирование: виды тестов и запуск

*Часть 14. Тестирование* · 168 из 213

Виды тестов: **модульные** (чистые функции: `decide`, `calculate_price`, `check_password`) и **интеграционные**
(HTTP-запрос → роутер → база). `@pytest.mark.parametrize` — один тест на таблицу входов и ожидаемых результатов.

Чего нет: компонентных и сквозных frontend-тестов (вёрстка и формы проверяются вручную на 360, 768 и 1280 px), нагрузочных тестов, CI. Один Node-тест `frontend/tests/rooms-plural.test.mjs` проверяет склонение счётчика каталога.

Запуск:

```bash
docker compose exec backend pytest
docker compose exec frontend node --test tests/rooms-plural.test.mjs
```

---

**Далее:** [169. Недостатки и развитие](169-nedostatki-i-razvitie.md) →

← [167](167-testirovanie-kak-ustroeny-testy.md) · [оглавление](README.md)
