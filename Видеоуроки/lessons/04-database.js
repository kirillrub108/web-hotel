lesson({
  id: 'database',
  short: '04 Данные',
  title: '04 · SQLAlchemy, PostgreSQL, миграции и модель данных',
  slides: [
    heroSlide('Данные: как база защищает бизнес-правила', 'Одиннадцать таблиц, ORM-модели, связи, снимки цен, транзакции и запрет двойного бронирования на уровне PostgreSQL.', ['PostgreSQL 16', 'SQLAlchemy 2', 'Alembic', 'транзакции'], 'Четвёртый урок — модель данных. Мы разберём не только поля, но и то, почему некоторые гарантии нельзя оставлять одному Python-коду.'),
    slide('SQL и реляционная база с нуля', [
      'Таблица похожа на лист: строка — одна запись, колонка — типизированный атрибут.',
      'Первичный ключ `id` однозначно определяет строку; внешний ключ ссылается на другую таблицу.',
      'SQL `SELECT` читает, `INSERT` создаёт, `UPDATE` меняет, `DELETE` удаляет.',
      'Ограничения `UNIQUE`, `CHECK`, `FOREIGN KEY`, `EXCLUDE` проверяет сама база при записи.',
    ], [
      'PostgreSQL — реляционная база. Данные лежат в связанных таблицах.',
      'Например, у брони есть room id и user id. Это внешние ключи: нельзя создать бронь на несуществующий номер или пользователя.',
      'Ограничения особенно важны при параллельных запросах: они действуют на последней линии защиты, непосредственно при записи.',
    ], { visual: 'database' }),
    slide('Карта одиннадцати таблиц по смыслу', [
      '`hotels`, `rooms`, `services` — справочники и настройки отеля.',
      '`users`, `sessions`, `email_tokens` — аккаунты, входы и одноразовые ссылки.',
      '`promos` — общие и персональные акции.',
      '`bookings`, `booking_events` — текущая бронь и неизменяемая история переходов.',
      '`service_orders`, `housekeeping_tasks` — работа отеля во время проживания.',
    ], [
      'Таблицы легче запомнить группами.',
      'Справочники описывают, что отель предлагает. Аккаунтные таблицы отвечают за доступ. Брони и события хранят основной процесс. Заказы и уборки описывают обслуживание.',
      'Связи идут от пользователя и номера к брони, а от брони — к её событиям, заказам и уборкам.',
    ], { visual: 'database' }),
    slide('ORM: объект Python вместо ручной сборки каждого SQL', [
      'ORM — Object-Relational Mapping: класс `Room` соответствует таблице `rooms`.',
      '`Mapped[int]` и `mapped_column` одновременно описывают тип Python и колонку базы.',
      '`select(Room).where(...)` собирает параметризованный SQL, а `db.scalars` возвращает объекты.',
      'Параметры не вставляются в SQL строкой, поэтому ORM помогает избегать SQL-инъекций.',
    ], [
      'SQLAlchemy — ORM. Она позволяет работать с привычными классами и выражениями Python.',
      'При этом это не магическая замена SQL: запросы всё равно выполняет PostgreSQL. В документации и логах их можно увидеть.',
      'Значения передаются драйверу отдельно от текста запроса, а не склеиваются с ним вручную.',
    ], { visual: 'layers' }),
    codeSlide('Модель номера: типы, уникальность и JSON', 'backend/app/models.py', 25, String.raw`
class Room(Base):
    __tablename__ = "rooms"

    id: Mapped[int] = mapped_column(primary_key=True)
    slug: Mapped[str] = mapped_column(String(60), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(120))
    description: Mapped[str] = mapped_column(Text)
    price_per_night: Mapped[int]
    capacity: Mapped[int]
    area: Mapped[int]
    amenities: Mapped[list[str]] = mapped_column(JSON)
    image: Mapped[str] = mapped_column(String(200))
    is_available: Mapped[bool] = mapped_column(default=True)
`, {
      26: 'Имя таблицы в PostgreSQL.',
      28: 'Первичный ключ создаёт уникальный идентификатор записи.',
      29: 'Slug уникален и индексирован: страница /rooms/lyuks быстро находит строку.',
      35: 'Удобства — JSON-массив строк: отдельная таблица здесь не нужна, поиска по ним нет.',
      37: 'Доступность управляет новыми бронями, но не удаляет историю.',
    }, [
      'Цены хранятся целыми рублями, поэтому нет ошибок округления копеек.',
      'Изображение — локальный путь, а не загруженный в базу бинарный файл.',
      'Снимок `is_available` не скрывает номер из старой брони.',
    ], 'Модель Room читается почти как описание таблицы. Обрати внимание на slug: уникальный индекс не даёт создать два разных номера с одним адресом.'),
    codeSlide('Бронь: снимок цены и контактов', 'backend/app/models.py', 57, String.raw`
class Booking(Base):
    __tablename__ = "bookings"

    id: Mapped[int] = mapped_column(primary_key=True)
    room_id: Mapped[int] = mapped_column(ForeignKey("rooms.id"), index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    guest_name: Mapped[str] = mapped_column(String(120))
    phone: Mapped[str] = mapped_column(String(40))
    check_in: Mapped[date] = mapped_column(Date)
    check_out: Mapped[date] = mapped_column(Date)
    guests: Mapped[int]
    comment: Mapped[str | None] = mapped_column(Text, default=None)
    status: Mapped[str] = mapped_column(String(20))
    decided_by: Mapped[str | None] = mapped_column(String(20), default=None)
    reason_codes: Mapped[list[str]] = mapped_column(ARRAY(String(32)), default=list)
    reason_text: Mapped[str | None] = mapped_column(Text, default=None)
    nights: Mapped[int]
    price_per_night: Mapped[int]
    discount: Mapped[int] = mapped_column(default=0)
    total_price: Mapped[int]
    promo_id: Mapped[int | None] = mapped_column(ForeignKey("promos.id", ondelete="RESTRICT"), index=True, default=None)
    cancelled_by: Mapped[str | None] = mapped_column(String(20), default=None)
    cancelled_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    room: Mapped[Room] = relationship()
    user: Mapped["User"] = relationship()
    promo: Mapped["Promo | None"] = relationship()
    events: Mapped[list["BookingEvent"]] = relationship(back_populates="booking", order_by="BookingEvent.id")
`, {
      61: 'Два внешних ключа связывают бронь с номером и владельцем.',
      64: 'Имя и телефон — исторический снимок, а не всегда текущий профиль.',
      71: 'Статус меняется только через change_status.',
      74: 'Массив PostgreSQL хранит компактные коды причин решения.',
      81: 'RESTRICT не позволяет удалить акцию, уже связанную с бронью.',
      84: 'server_default=func.now() ставит время самой базой.',
      90: 'relationship даёт доступ к связанным объектам; события упорядочены по id.',
    }, [
      'Ночи, цена за ночь, скидка и итог сохранены отдельно в брони.',
      'После изменения прайса историческая сумма не пересчитывается.',
      '`DateTime(timezone=True)` хранит моменты с учётом зоны, а даты проживания остаются просто `Date`.',
    ], [
      'Booking — центральная запись проекта.',
      'В ней есть ссылки на текущие сущности и снимки значений. Ссылка отвечает на вопрос «какой номер», а снимок — «сколько это стоило именно тогда».',
      'Журнал событий связан отношением events и сортируется по идентификатору, потому что события одной транзакции могут иметь одинаковое время.',
    ]),
    codeSlide('Журнал брони: история только пополняется', 'backend/app/models.py', 93, String.raw`
class BookingEvent(Base):
    __tablename__ = "booking_events"

    id: Mapped[int] = mapped_column(primary_key=True)
    booking_id: Mapped[int] = mapped_column(ForeignKey("bookings.id", ondelete="CASCADE"), index=True)
    from_status: Mapped[str | None] = mapped_column(String(20))
    to_status: Mapped[str] = mapped_column(String(20))
    actor: Mapped[str] = mapped_column(String(20))
    actor_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    reason_codes: Mapped[list[str]] = mapped_column(ARRAY(String(32)), default=list)
    reason_text: Mapped[str | None] = mapped_column(Text, default=None)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    booking: Mapped[Booking] = relationship(back_populates="events")
`, {
      98: 'CASCADE удалит журнал вместе с самой бронью; через API брони не удаляются.',
      99: 'from_status=None обозначает событие создания заявки.',
      101: 'Actor различает system, admin и guest.',
      102: 'SET NULL сохраняет событие, даже если пользователь-исполнитель удалён.',
      104: 'Причина относится к конкретному переходу, а не только к текущему состоянию.',
    }, [
      'Журнал отвечает не «какой статус сейчас», а «как мы сюда пришли».',
      'Компонент `BookingTimeline.vue` использует эти записи и в кабинете, и в админке.',
      'Создание и автоподтверждение — два события, хотя гость получает одно итоговое письмо.',
    ], 'Booking Event — аудит. По нему можно восстановить, кто и когда подтвердил, отклонил или отменил бронь и с какими причинами.'),
    codeSlide('Главная гарантия: запрет пересечения подтверждённых броней', 'backend/migrations/versions/0001_initial.py', 64, String.raw`
    # Два подтверждённых заезда в один номер на пересекающиеся даты база не примет даже при гонке запросов.
    # daterange по умолчанию полуоткрытый [check_in, check_out): выезд утром и заезд днём в тот же день не конфликтуют.
    op.execute(
        "ALTER TABLE bookings ADD CONSTRAINT bookings_no_overlap "
        "EXCLUDE USING gist (room_id WITH =, daterange(check_in, check_out) WITH &&) "
        "WHERE (status = 'confirmed')"
    )
`, {
      66: 'Ограничение создаётся миграцией, потому что обычная модель SQLAlchemy его не выражает.',
      67: 'room_id WITH =: сравнение относится к одному и тому же номеру.',
      68: 'Оператор && означает пересечение диапазонов дат.',
      69: 'WHERE оставляет проверку только для confirmed: pending, declined и cancelled не блокируют даты.',
    }, [
      '`daterange(check_in, check_out)` — полуоткрытый интервал: день выезда не входит.',
      'Выезд 13-го и заезд 13-го совместимы; пересечение ночей — нет.',
      'Расширение `btree_gist` позволяет сочетать равенство целого `room_id` с GiST-индексом диапазона.',
    ], [
      'Это самое важное ограничение проекта.',
      'Проверка свободных дат в Python нужна для дружелюбного сообщения, но сама по себе она уязвима к гонке: два запроса могут одновременно увидеть свободный номер.',
      'База проверяет ограничение при записи и принимает только одну подтверждённую бронь. Вторая получает Integrity Error, а API возвращает четыреста девять.',
    ], { point: 'Гарантию даёт PostgreSQL в момент записи, а не предварительный SELECT.' }),
    slide('Транзакция: всё вместе или ничего', [
      'Транзакция группирует изменения: `COMMIT` фиксирует их, `ROLLBACK` отменяет.',
      'В Kivana `change_status` меняет статус, пишет событие и вызывает связанные действия без commit.',
      '`flush` отправляет изменения в базу внутри текущей транзакции и позволяет поймать ограничение.',
      'Роутер коммитит весь запрос; при ошибке не остаётся ни половины статуса, ни лишних уборок.',
    ], [
      'Транзакция — атомарная единица работы.',
      'Представь подтверждение: нужно изменить статус, добавить событие и создать расписание. Сохранить только статус было бы некорректно.',
      'Flush ещё не равен commit. Он заставляет базу проверить изменения сейчас, но роутер позже решает, фиксировать ли всю операцию.',
    ], { visual: 'layers' }),
    slide('Alembic: версия схемы вместо ручных правок базы', [
      '`0001_initial` — гостиница, номера, брони и `bookings_no_overlap`.',
      '`0002_accounts` — пользователи, сессии, почтовые токены.',
      '`0003_booking_lifecycle` — статусы, владелец, снимок цены и журнал.',
      '`0004_crm_promos` — заметки CRM и акции; `0005_services_housekeeping` — услуги и уборки.',
      'После модели создают `alembic revision --autogenerate`, но CHECK и EXCLUDE проверяют вручную.',
    ], [
      'Alembic хранит изменения схемы как последовательность версий Python.',
      'Команда upgrade head применяет недостающие миграции в правильном порядке. Это воспроизводимо на новой машине.',
      'Autogenerate полезен, но не всеведущ: специальные PostgreSQL-ограничения нужно читать и при необходимости дописывать руками.',
    ], { term: ['$|docker compose exec backend alembic current', '$|docker compose exec backend alembic check', '# после изменения модели:', '$|docker compose exec backend alembic revision --autogenerate -m "add field"', '$|docker compose exec backend alembic upgrade head'] }),
    slide('Seed и время отеля: два источника предсказуемости', [
      'Seed создаёт справочники, администратора и демо-данные в пустой базе.',
      'Недостающие `slug` добавляются, существующие записи не перезаписываются.',
      'Демо-брони проходят через те же `submit_booking` и `change_status`, что и API.',
      '`hotel_time.py` централизует `HOTEL_TZ=Europe/Moscow`: даты, дедлайны и просрочка не зависят от UTC-сервера.',
    ], [
      'Сид — это код начального наполнения, а не создание схемы. Схему уже подготовил Alembic.',
      'Повторный запуск безопасен: существующие номера и пароль администратора не перезаписываются.',
      'Все «сегодня» вычисляются в часовом поясе отеля. Это особенно заметно ночью, когда в UTC ещё вчера, а в Москве уже новая дата.',
    ], { visual: 'database' }),
    quizSlide('Проверка: данные и гарантии', [
      { q: 'Кто окончательно запрещает две подтверждённые пересекающиеся брони?', o: ['CSS', 'Ограничение EXCLUDE в PostgreSQL', 'Только кнопка формы'], a: 1, w: 'bookings_no_overlap срабатывает при записи в базу.' },
      { q: 'Почему выезд и заезд в один день совместимы?', o: ['Даты не сравниваются', 'Диапазон [check_in, check_out) не включает день выезда', 'Так решил браузер'], a: 1, w: 'Полуоткрытый daterange не считает общую границу пересечением.' },
      { q: 'Зачем в брони хранится total_price?', o: ['Как исторический снимок расчёта', 'Чтобы цена всегда менялась с прайсом', 'Для пароля'], a: 0, w: 'Прайс меняется для будущих заявок, история остаётся прежней.' },
      { q: 'Чем flush отличается от commit?', o: ['Ничем', 'Flush отправляет изменения внутри транзакции, commit фиксирует её', 'Flush удаляет базу'], a: 1, w: 'Роутер ещё может откатить изменения после flush.' },
      { q: 'Что создаёт таблицы при старте?', o: ['Nuxt', 'Alembic upgrade head', 'Swagger'], a: 1, w: 'Seed запускается после миграций и работает с уже готовой схемой.' },
    ]),
    slide('Практика: проверь модель через SQL', [
      'Подключись к контейнеру базы через `docker compose exec db psql -U kivana -d kivana`.',
      'Выполни `\\dt` и сопоставь одиннадцать таблиц со схемой урока.',
      'Посмотри `\\d bookings`: найди CHECK, внешние ключи и EXCLUDE.',
      'Выполни выборку номеров и сравни её с JSON из `/api/rooms`.',
    ], 'Теперь посмотри на базу напрямую. Команда обратная косая d в psql показывает структуру таблицы и её ограничения. Ничего не изменяй: этот практикум только читает схему.', { term: ['$|docker compose exec db psql -U kivana -d kivana', 'kivana=#|\\dt', 'kivana=#|\\d bookings', 'kivana=#|SELECT slug, price_per_night, capacity FROM rooms ORDER BY price_per_night;', 'kivana=#|\\q'], checklist: ['Найдены все таблицы', 'Найдено bookings_no_overlap', 'Сравнены SQL-строки и JSON', 'Понятен смысл полуоткрытого диапазона'] }),
  ],
})
