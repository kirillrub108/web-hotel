# 142. Безопасность (1/2)

*Часть 11. Безопасность* · 142 из 213

| Угроза | Мера | Где |
|---|---|---|
| Утечка паролей из базы | Argon2id с солью; открытый пароль не хранится нигде | [passwords.py](../../backend/app/passwords.py) |
| Слабые пароли | От 15 символов, zxcvbn ≥ 3, проверка на сходство с email и именем | [passwords.py](../../backend/app/passwords.py) |
| Кража сессии через XSS | Cookie `HttpOnly` | [sessions.py](../../backend/app/sessions.py) |
| Утечка сессий из базы | В базе SHA-256 токена | [security.py](../../backend/app/security.py) |
| CSRF | `SameSite=Lax`; все изменяющие действия — не GET | [sessions.py](../../backend/app/sessions.py) |
| Перебор пароля | Ограничение частоты (10 с IP, 30 всего за 10 минут); медленный хэш | [security.py](../../backend/app/security.py) |
| Перечисление пользователей | Одинаковые ответы регистрации и сброса; выравнивание времени входа | [auth.py](../../backend/app/routers/auth.py) |
| SQL-инъекция | Запросы через ORM с параметрами; `escape_like` в поиске | [crm.py](../../backend/app/crm.py) |
| Доступ к чужим данным | Фильтр по владельцу; чужое = 404 | [booking_lifecycle.py](../../backend/app/booking_lifecycle.py) |
| Повышение прав | `require_admin` на всём роутере; роль в базе, а не в cookie | [sessions.py](../../backend/app/sessions.py) |

---

**Далее:** [143. Безопасность (2/2)](143-bezopasnost-2-2.md) →

← [141](141-zakaz-uslugi-i-vybor-uborki.md) · [оглавление](README.md)
