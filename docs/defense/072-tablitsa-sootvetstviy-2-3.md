# 072. Таблица соответствий (2/3)

*Часть 4. Мост: Django ↔ курсовая* · 72 из 213

| В лабораторных (Django) | В курсовой | Файл |
|---|---|---|
| `request.user` | `Depends(require_user)` | [sessions.py](../../backend/app/sessions.py) |
| `LoginRequiredMixin`, `is_staff` | `require_user`, `require_admin` | [sessions.py](../../backend/app/sessions.py) |
| Форма (`forms.py`), `is_valid()` | Схема Pydantic, автоматический 422 | [schemas.py](../../backend/app/schemas.py) |
| Шаблон `.html`, `{% %}` | Компонент `.vue`, `v-if`/`v-for` | [pages/](../../frontend/app/pages/) |
| `base.html` + `{% block %}` | `app.vue` + `<NuxtPage />` | [app.vue](../../frontend/app/app.vue) |
| `{% include %}` | Компонент | [components/](../../frontend/app/components/) |
| Контекст | Данные `useFetch` | — |
| `django.contrib.auth` | Свои вход, сессии, пароли | [auth.py](../../backend/app/routers/auth.py) |
| `django.contrib.sessions` | Таблица `sessions` | [sessions.py](../../backend/app/sessions.py) |
| `django.contrib.admin` | Своя админка | [pages/admin/](../../frontend/app/pages/admin/) |

---

**Далее:** [073. Таблица соответствий (3/3)](073-tablitsa-sootvetstviy-3-3.md) →

← [071](071-tablitsa-sootvetstviy-1-3.md) · [оглавление](README.md)
