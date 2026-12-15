# 118. `passwords.py` — политика паролей

*Часть 9. Backend: разбор кода по файлам* · 118 из 213

```python
def check_password(password, *, email, full_name) -> str | None:
    password = normalize_password(password)            # Unicode NFC
    if len(password) < PASSWORD_MIN_LENGTH: return "Пароль должен быть не короче 15 символов"
    if len(password) > PASSWORD_MAX_LENGTH: return "... не длиннее 128 символов"
    words = [email, email.partition("@")[0], full_name, *SITE_WORDS]
    result = zxcvbn(password, user_inputs=[w for w in words if len(w) >= 3], ...)
    if result["score"] >= MIN_ZXCVBN_SCORE:             # оценка 0–4, нужно ≥ 3
        return None
    ...  # понятная причина: похож на email, распространённый, предсказуемый
```

- Политика по **NIST SP 800-63B**: важна **длина** (от 15 символов) и проверка по словарям; требования «заглавная + цифра + спецсимвол» NIST не рекомендует — они ведут к шаблонам вроде `Password1!`.
- **zxcvbn** оценивает, насколько легко пароль угадать: словари частых паролей, имена, клавиатурные последовательности, повторы, плюс слова самого пользователя (email, имя, название сайта).
- **NFC-нормализация:** буква «й» может быть набрана одним символом или двумя (и + знак); нормализация даёт одинаковый хэш.
- `hash_password` — Argon2id с солью (соль и параметры хранятся внутри строки хэша). `verify_password` — проверка. `needs_rehash` — если параметры алгоритма в библиотеке усилились, хэш пересчитывается при следующем входе.

---

**Далее:** [119. `hotel_time.py` — время отеля](119-hotel-time-py-vremya-otelya.md) →

← [117](117-sessions-py-tsepochka-zavisimostey.md) · [оглавление](README.md)
