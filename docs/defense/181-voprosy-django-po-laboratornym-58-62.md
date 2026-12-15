# 181. Вопросы: django (по лабораторным) (58–62)

*Часть 16. Банк вопросов с ответами* · 181 из 213

58. **Как устроена корзина?** Словарь в сессии `{id: {quantity, price}}`; класс `Cart` с `add`, `remove`, `__iter__`, `get_total_price`, `clear`.

59. **Зачем `session.modified = True`?** Django не видит изменение вложенного словаря.

60. **`MEDIA_ROOT` и `STATIC_URL`?** Загруженные файлы и статические файлы проекта.

61. **Почему курсовая не на Django?** — [готовый ответ](074-pochemu-ne-django-gotovyy-otvet.md).

62. **Покажите в курсовой аналог модели / представления / формы / шаблона.** `models.py` / функция в `routers/` / схема в `schemas.py` / `<template>` в `.vue`.

---

**Далее:** [182. Вопросы: архитектура (63–69)](182-voprosy-arhitektura-63-69.md) →

← [180](180-voprosy-django-po-laboratornym-53-57.md) · [оглавление](README.md)
