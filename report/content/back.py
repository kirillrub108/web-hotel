"""Заключение, список источников, приложения, сведения о самостоятельности."""

TOPIC = "Разработка web-приложения гостиницы"

CONCLUSION = [
    ("structural", "Заключение"),
    ("p", f"В ходе курсовой работы по теме «{TOPIC}» проанализированы предметная область, аналоги и "
          "инструментальные средства. Получены следующие результаты:"),
    ("nlist", [
        "Построена организационная модель гостиницы и определены функции посетителя, гостя и администратора;",
        "Спроектированы логическая и физическая модели из одиннадцати сущностей, включая ограничения целостности "
        "и защиту от двойного бронирования;",
        "Разработаны диаграммы размещения, вариантов использования и деятельности для ключевых сценариев;",
        "Реализованы регистрация, бронирование с расчётом цены и промокодами, история решений, заказ услуг и "
        "выбор уборки;",
        "Созданы интерфейсы администратора для обработки заявок, клиентов, номеров, акций, услуг, заказов и "
        "графика уборки.",
    ]),
    ("p", "Поставленные задачи выполнены, цель курсовой работы достигнута."),
]

REFERENCES = [
    ("structural", "Список использованных источников"),
    ("references",),
]

# (буква, название, [(подпись, путь от корня репозитория, способ выбора фрагмента), ...])
APPENDICES = [
    ("А", "Конфигурация и развёртывание web-приложения", [
        ("Сервисы и порядок запуска в docker-compose.yml", "docker-compose.yml", "lines:1-25,48-48,51-79"),
        ("Проксирование API в frontend/nuxt.config.ts", "frontend/nuxt.config.ts", "lines:1-3,7-7,31-33,36-36"),
    ]),
    ("Б", "Маршрутизация и проверка доступа", [
        ("Регистрация маршрутов в backend/app/main.py", "backend/app/main.py", None),
        ("Проверка пользователя и роли в backend/app/sessions.py", "backend/app/sessions.py",
         "defs:get_current_user,require_user,require_verified_user,require_admin"),
        ("Защита страниц в frontend/app/middleware/auth.global.ts",
         "frontend/app/middleware/auth.global.ts", None),
    ]),
    ("В", "Ключевые обработчики серверной части", [
        ("Создание брони и переходы статусов в backend/app/booking_lifecycle.py",
         "backend/app/booking_lifecycle.py", "defs:change_status,submit_booking"),
        ("Решения администратора в backend/app/routers/admin.py", "backend/app/routers/admin.py",
         "defs:admin_transition,confirm_booking,decline_booking,cancel_booking"),
        ("Создание, редактирование и загрузка фото в backend/app/routers/admin_rooms.py", "backend/app/routers/admin_rooms.py",
         "defs:image_kind,upload_room_image,create_room,update_room"),
    ]),
    ("Г", "Модели, правила и ограничения данных", [
        ("Модели номера, брони, событий и уборки в backend/app/models.py", "backend/app/models.py",
         "defs:Room,BookingStatus,Actor,Booking,BookingEvent,HousekeepingKind,HousekeepingSlot,HousekeepingStatus,HousekeepingTask"),
        ("Причины, цена и автоматическое решение в backend/app/booking_rules.py", "backend/app/booking_rules.py",
         "defs:AUTO_CONFIRM_MAX_NIGHTS,AUTO_CONFIRM_MAX_TOTAL,AUTO_CONFIRM_MAX_LEAD_DAYS,Reason,REASON_TEXTS,reason_texts,Price,calculate_price,decide"),
        ("Валидация и видимость причин в backend/app/schemas.py", "backend/app/schemas.py",
         "defs:RoomImageOut,RoomIn,RoomCreate,ReasonsOut,GuestBookingOut,AdminBookingOut,AdminBookingEventOut"),
        ("Ограничение двойного бронирования в миграции 0001", "backend/migrations/versions/0001_initial.py",
         "lines:64-70"),
        ("Ограничения уборки в миграции 0005", "backend/migrations/versions/0005_services_housekeeping.py",
         "lines:53-70"),
        ("Добавление числа комнат в миграции 0006", "backend/migrations/versions/0006_room_count.py",
         "defs:upgrade"),
    ]),
    ("Д", "Ключевые фрагменты клиентской части", [
        ("Котировка и отправка заявки в BookingForm.vue", "frontend/app/components/BookingForm.vue",
         "lines:46-130"),
        ("Фильтры каталога в frontend/app/pages/rooms/index.vue", "frontend/app/pages/rooms/index.vue", "script"),
        ("Загрузка и обработка заявок в frontend/app/pages/admin/index.vue",
         "frontend/app/pages/admin/index.vue", "script"),
    ]),
]

SELF_CHECK = {
    "title": "Сведения о самостоятельности выполнения работы",
    "paragraphs": [
        f"Курсовая работа «{TOPIC}» выполнена мной самостоятельно.",
        "Используемые в работе материалы и концепции из публикуемой литературы и других источников имеют "
        "ссылки на них.",
        "Один печатный экземпляр работы и электронный вариант работы передан мной на кафедру.",
    ],
    "signature": "«   »  января 2027 г.          __________________          К.С. Рубец",
    "signature_hint": "(подпись)",
}
