# 131. `mail.py` и `mail_templates.py`

*Часть 9. Backend: разбор кода по файлам* · 131 из 213

Три режима (`MAIL_BACKEND`): `resend` — отправка через HTTP API сервиса Resend; `console` — письмо печатается в лог
(всё работает без ключа; ссылку подтверждения берут из `docker compose logs backend`); `memory` — письма копятся
в списке `outbox` для тестов. Ошибка отправки пишется в лог и не ломает ответ. В шаблонах текст экранируется `html.escape`.

---

**Далее:** [132. Роутеры](132-routery.md) →

← [130](130-room-service-py-i-housekeeping-py.md) · [оглавление](README.md)
