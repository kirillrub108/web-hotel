# 019. Аутентификация, авторизация, сессии, cookie: cookie

*Часть 2. Теория web с нуля* · 19 из 213

**Cookie** — небольшая запись, которую сервер просит браузер сохранить (`Set-Cookie`) и которую браузер сам прикладывает
к каждому следующему запросу на этот сайт. Флаги:

| Флаг | Смысл |
|---|---|
| `HttpOnly` | JavaScript не может прочитать cookie → защита от кражи через XSS |
| `Secure` | Отправляется только по HTTPS |
| `SameSite=Lax` | Не отправляется с чужих сайтов при POST → защита от CSRF |
| `Max-Age` | Срок жизни в секундах |

---

**Далее:** [020. Аутентификация, авторизация, сессии, cookie: сессия и JWT](020-autentifikatsiya-avtorizatsiya-sessii-cookie-sessi.md) →

← [018](018-autentifikatsiya-avtorizatsiya-sessii-cookie.md) · [оглавление](README.md)
