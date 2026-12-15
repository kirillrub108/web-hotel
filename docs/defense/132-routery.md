# 132. Роутеры

*Часть 9. Backend: разбор кода по файлам* · 132 из 213

| Файл | Префикс | Права | Что делает |
|---|---|---|---|
| [hotel.py](../../backend/app/routers/hotel.py) | `/api/hotel` | все | Сведения о гостинице |
| [rooms.py](../../backend/app/routers/rooms.py) | `/api/rooms` | все | Список с фильтрами, номер по slug, котировка `/{slug}/quote` |
| [services.py](../../backend/app/routers/services.py) | `/api/services` | все | Каталог активных услуг |
| [bookings.py](../../backend/app/routers/bookings.py) | `/api/bookings` | подтверждённая почта | Создание брони |
| [auth.py](../../backend/app/routers/auth.py) | `/api/auth` | разные | Регистрация, вход, выход, `me`, подтверждение почты, сброс и смена пароля |
| [account.py](../../backend/app/routers/account.py) | `/api/account` | вошедший | Профиль, акции, свои брони, отмена, заказ услуг, слот уборки |
| [admin.py](../../backend/app/routers/admin.py) | `/api/admin` | админ | Заявки: список, детали, подтвердить, отклонить, отменить |
| [admin_crm.py](../../backend/app/routers/admin_crm.py) | `/api/admin` | админ | Клиенты и акции |
| [admin_rooms.py](../../backend/app/routers/admin_rooms.py) | `/api/admin/rooms` | админ | Правка цены, описания, доступности |
| [admin_services.py](../../backend/app/routers/admin_services.py) | `/api/admin` | админ | Услуги, заказы услуг, расписание уборок |

---

**Далее:** [133. Роутеры: как читать обработчик](133-routery-kak-chitat-obrabotchik.md) →

← [131](131-mail-py-i-mail-templates-py.md) · [оглавление](README.md)
