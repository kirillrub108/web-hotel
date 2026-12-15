# 053. ЛР 10: вопросы

*Часть 3. Теория по лабораторным (Django)* · 53 из 213

Вопросы:

- **Почему POST, а не GET?** Запрос меняет базу; данные не попадают в адресную строку и историю.
- **Что будет без `{% csrf_token %}`?** 403 Forbidden (CSRF verification failed).
- **Аналог в курсовой:** форма Django ↔ схема Pydantic ([schemas.py](../../backend/app/schemas.py)): `BookingCreate` описывает поля и ограничения, FastAPI сам проверяет тело запроса и возвращает 422. `cleaned_data` ↔ объект `payload`. HTML-форму рисует Vue ([BookingForm.vue](../../frontend/app/components/BookingForm.vue)). Вместо CSRF-токена — cookie `SameSite=Lax`.

---

**Далее:** [054. ЛР 11. Редактирование, удаление, Bootstrap, обобщённые представления](054-lr-11-redaktirovanie-udalenie-bootstrap-obobschenn.md) →

← [052](052-lr-10-kak-rabotaet-forma.md) · [оглавление](README.md)
