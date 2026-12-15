# 143. Безопасность (2/2)

*Часть 11. Безопасность* · 143 из 213

| Угроза | Мера | Где |
|---|---|---|
| Утечка служебных полей | `response_model` отдаёт только поля схемы | [schemas.py](../../backend/app/schemas.py) |
| Спам заявками | Лимит частоты + не больше 3 заявок на рассмотрении | [bookings.py](../../backend/app/routers/bookings.py) |
| Спам письмами на чужой адрес | Не чаще раза в минуту и 5 в час на адрес | [auth.py](../../backend/app/routers/auth.py) |
| Повторное использование ссылки | Токен одноразовый (`used_at`), срок 24 ч / 1 ч; новый гасит старые | [auth.py](../../backend/app/routers/auth.py) |
| Open redirect | `next` только вида `/...`, не `//...` | [login.vue](../../frontend/app/pages/login.vue) |
| Доступ к базе извне | Порты 5432 и 8000 привязаны к `127.0.0.1` | [docker-compose.yml](../../docker-compose.yml) |
| Персональные данные | Согласие на обработку при регистрации (`consent_at`), страница политики | [register.vue](../../frontend/app/pages/register.vue) |

---

**Далее:** [144. Безопасность: ограничения и проверка прав](144-bezopasnost-ogranicheniya-i-proverka-prav.md) →

← [142](142-bezopasnost-1-2.md) · [оглавление](README.md)
