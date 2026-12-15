# 113. `security.py` — токены и ограничение частоты

*Часть 9. Backend: разбор кода по файлам* · 113 из 213

```python
def new_token() -> tuple[str, str]:
    token = secrets.token_urlsafe(32)        # 32 случайных байта → строка для cookie или ссылки
    return token, hash_token(token)          # в БД — только sha256

class RateLimiter:
    def __call__(self, request: Request) -> None:
        now = time.monotonic()
        key = "*" if not self.per_client else (request.client.host if request.client else "unknown")
        recent = [hit for hit in self.hits[key] if now - hit < self.window_seconds]
        if len(recent) >= self.limit:
            raise HTTPException(status_code=429, detail="Слишком много запросов...")
        recent.append(now)
        self.hits[key] = recent
```

---

**Далее:** [114. security.py: как работает лимит](114-security-py-kak-rabotaet-limit.md) →

← [112](112-schemas-py-pravila-shem.md) · [оглавление](README.md)
