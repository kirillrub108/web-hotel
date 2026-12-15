# 116. `sessions.py` — вход и права

*Часть 9. Backend: разбор кода по файлам* · 116 из 213

```python
def start_session(db, user, response):
    now = datetime.now(UTC)
    db.execute(delete(UserSession).where(UserSession.user_id == user.id, UserSession.expires_at <= now))
    token, token_hash = new_token()
    ttl = session_ttl(user)                       # гость — 14 дней, администратор — 12 часов
    db.add(UserSession(user_id=user.id, token_hash=token_hash, expires_at=now + ttl))
    response.set_cookie(SESSION_COOKIE, token, max_age=int(ttl.total_seconds()),
                        httponly=True, samesite="lax", secure=COOKIE_SECURE)

def get_current_user(request, db=Depends(get_db)) -> User | None:
    token = request.cookies.get(SESSION_COOKIE)
    if not token:
        return None
    return db.scalar(select(User).join(UserSession, UserSession.user_id == User.id).where(
        UserSession.token_hash == hash_token(token),
        UserSession.expires_at > datetime.now(UTC),
        User.is_active))
```

- Браузеру уходит **сам токен** в cookie `kivana_session`; в базе — **только его SHA-256**. Украденный дамп базы не даёт войти.
- `get_current_user` — одним запросом с `JOIN` находит пользователя по хэшу токена; проверяет срок и `is_active`.

---

**Далее:** [117. sessions.py: цепочка зависимостей](117-sessions-py-tsepochka-zavisimostey.md) →

← [115](115-security-py-tablitsa-limitov.md) · [оглавление](README.md)
