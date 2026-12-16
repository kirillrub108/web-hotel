lesson({
  id: 'services',
  short: '11 Сервис',
  title: '11 · Услуги, еда в номер и расписание уборок',
  slides: [
    heroSlide('Обслуживание проживания', 'Каталог услуг, заказ с проверкой времени, снимок цены, рабочие статусы и автоматическое расписание уборок.', ['service_orders', 'housekeeping_tasks', 'ORDER_TRANSITIONS', 'day_board'], 'Одиннадцатый урок — всё, что происходит после подтверждения брони: еда, дополнительные услуги и ежедневная работа персонала.'),
    shotSlide('Публичный каталог услуг', '05-services', [
      '`GET /api/services` возвращает только `is_active=true` и сортирует по `sort_order`.',
      'Категории: еда, уборка, трансфер, wellness и другие.',
      'Цена может быть `per_item` — за штуку, или `per_stay` — за всё проживание.',
      'Отключённая услуга исчезает из каталога, но остаётся читаемой в старых заказах.',
    ], [
      'Каталог услуг публичный, как и каталог номеров.',
      'Однако заказ создаётся не со страницы каталога, а из карточки подтверждённой брони, потому что нужны конкретные даты проживания.',
      'Тип цены влияет на количество: трансфер за проживание всегда имеет количество один, блюдо можно умножать.',
    ], [[8, 26, 84, 23]]),
    shotSlide('Новый заказ из карточки брони', '12-booking-detail', [
      'Гость выбирает услугу, количество, время и комментарий.',
      'Форма доступна при `can_order=true`: бронь confirmed и проживание не завершено.',
      'Границы `datetime-local` приходят в `order_window` от backend.',
      'После создания API возвращает полный `GuestBookingDetail` с новым заказом и суммой.',
    ], [
      'Заказ привязан к брони, а не просто к аккаунту.',
      'Это позволяет точно знать номер и проживание. Окно выбора начинается с времени заезда и заканчивается временем выезда.',
      'После сохранения страница не собирает разные блоки вручную: она получает обновлённый detail целиком.',
    ]),
    codeSlide('Правила времени: проживание, прошлое и часы кухни', 'backend/app/room_service.py', 37, String.raw`
def order_window(booking: Booking, hotel: Hotel) -> tuple[datetime, datetime]:
    return (
        hotel_time.hotel_datetime(booking.check_in, hotel.check_in_time),
        hotel_time.hotel_datetime(booking.check_out, hotel.check_out_time),
    )


def can_order(booking: Booking) -> bool:
    if booking.status != BookingStatus.CONFIRMED:
        return False
    shown = display_status(booking.status, booking.check_in, booking.check_out, hotel_time.hotel_today())
    return shown != DisplayStatus.COMPLETED


def check_order_time(service: Service, scheduled_at: datetime, booking: Booking, hotel: Hotel) -> None:
    start, end = order_window(booking, hotel)
    if not start <= scheduled_at <= end:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Время заказа должно быть в пределах проживания: с {start:%d.%m %H:%M} по {end:%d.%m %H:%M}",
        )
    if scheduled_at < hotel_time.hotel_now():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Нельзя заказать на прошедшее время")
    local_time = scheduled_at.astimezone(hotel_time.HOTEL_TZ).time()
    if service.category == ServiceCategory.FOOD and not ROOM_SERVICE_START <= local_time < ROOM_SERVICE_END:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Еду в номер заказывают с {ROOM_SERVICE_START:%H:%M} до {ROOM_SERVICE_END:%H:%M}",
        )
`, {
      37: 'Окно строится из дат брони и строк отеля 14:00/12:00 в HOTEL_TZ.',
      45: 'can_order отклоняет pending, declined, cancelled и completed.',
      53: 'Назначенное время должно быть внутри проживания включительно по границам.',
      60: 'Прошедший момент запрещён отдельным правилом.',
      62: 'Время переводится в зону отеля перед проверкой кухни.',
      63: 'Только food ограничена ROOM_SERVICE_HOURS; 23:00 уже не входит по умолчанию.',
    }, [
      'Pydantic получает datetime-local без пояса и присваивает зону отеля.',
      'Backend проверяет три независимых правила: внутри проживания, не в прошлом и для еды в часы кухни.',
      'Остальные услуги можно назначать в любое допустимое время проживания.',
    ], 'Время — важная бизнес-граница. Например, заказ на завтрак нельзя оформить до заезда, после выезда или в два часа ночи при стандартных часах кухни.'),
    codeSlide('Создание заказа: активность и снимок стоимости', 'backend/app/room_service.py', 70, String.raw`
def create_order(
    db: Session,
    booking: Booking,
    hotel: Hotel,
    service: Service,
    quantity: int,
    scheduled_at: datetime,
    comment: str | None,
) -> ServiceOrder:
    if not can_order(booking):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Услуги можно заказать только к подтверждённой брони, пока проживание не закончилось",
        )
    if not service.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Эта услуга сейчас недоступна")
    check_order_time(service, scheduled_at, booking, hotel)
    quantity = 1 if service.unit == ServiceUnit.PER_STAY else quantity
    order = ServiceOrder(
        booking=booking,
        service=service,
        quantity=quantity,
        unit_price=service.price,
        total=service.price * quantity,
        scheduled_at=scheduled_at,
        comment=comment,
    )
    db.add(order)
    db.flush()
    return order
`, {
      80: 'can_order повторяет правило на backend независимо от видимости формы.',
      85: 'Неактивную услугу нельзя заказать по старому или вручную подставленному id.',
      89: 'per_stay принудительно получает quantity=1.',
      93: 'unit_price сохраняет цену каталога на момент заказа.',
      94: 'total вычисляет сервер, а не принимает из браузера.',
      100: 'Flush назначает id в текущей транзакции; commit выполняет роутер.',
    }, [
      'Если цена услуги позже изменится, этот заказ сохранит прежние unit price и total.',
      'Услугу с заказами нельзя удалить из-за RESTRICT; её деактивируют.',
      'При создании роутер блокирует бронь FOR UPDATE, поэтому параллельная отмена и заказ не пройдут в противоречивом порядке.',
    ], 'Создание заказа повторяет важную идею брони: историческая цена — снимок, а вычисления выполняет сервер.'),
    slide('Статусы заказа: кто что может сделать', [
      '`new → accepted` — администратор принимает заказ.',
      '`accepted → done` — администратор отмечает выполнение.',
      'Гость отменяет только `new`; администратор — `new` и `accepted`.',
      'Система отменяет `new` и `accepted` при отмене брони.',
      '`done` остаётся в истории; из cancelled и done обратных действий в таблице нет.',
    ], [
      'У заказа своя маленькая машина статусов ORDER TRANSITIONS.',
      'Гость видит кнопку отмены только у нового заказа. После принятия нужно связаться с отелем.',
      'Если бронь отменена, открытые заказы отменяются автоматически от имени system, а выполненные сохраняются.',
    ], { visual: 'services' }),
    shotSlide('Очередь заказов для администратора', '24-admin-service-orders', [
      'По умолчанию открыты `new`; фильтры отбирают статус и дату назначения.',
      'В строке видны услуга, сумма, номер, гость, телефон и комментарий.',
      'Кнопки соответствуют ORDER_TRANSITIONS: «Принять», затем «Выполнен».',
      'Отключённая услуга остаётся в заказе с отметкой, а не ломает список.',
    ], [
      'Администратор работает с заказами как с очередью.',
      'Дата фильтрует не день создания, а назначенный момент scheduled at. Сутки считаются по времени отеля.',
      'После PATCH список обновляется; недопустимый переход получит 409 от общей функции.',
    ], [[9, 21, 81, 12], [9, 37, 81, 47]]),
    codeSlide('Генерация уборок: между заездом и выездом', 'backend/app/housekeeping.py', 26, String.raw`
def create_stay_tasks(db: Session, booking: Booking) -> None:
    day = booking.check_in + timedelta(days=1)
    while day < booking.check_out:
        db.add(HousekeepingTask(booking=booking, room_id=booking.room_id, date=day, kind=HousekeepingKind.DAILY))
        day += timedelta(days=1)
    db.add(
        HousekeepingTask(
            booking=booking, room_id=booking.room_id, date=booking.check_out, kind=HousekeepingKind.CHECKOUT
        )
    )
    db.flush()
`, {
      32: 'Первая daily назначается на день после заезда, а не на день заезда.',
      33: 'Цикл создаёт ежедневные записи строго до check_out.',
      32: 'Отдельная checkout всегда создаётся на дату выезда.',
      36: 'Проживание на одну ночь получает только checkout.',
    }, [
      'При подтверждении change status вызывает create stay tasks.',
      'Для брони с десятого по тринадцатое будут daily на одиннадцатое и двенадцатое и checkout тринадцатого.',
      'Уникальное ограничение booking id, date, kind не даёт создать дубль одной задачи.',
    ], 'Уборки — материальные строки, потому что гость позже меняет слот, а администратор отмечает выполнение. Вычислять их каждый раз на лету было бы недостаточно.'),
    slide('Выбор гостя: утро, день, вечер или «Не беспокоить»', [
      'Слоты: `morning` 09–12, `day` 12–15, `evening` 15–18, `dnd`.',
      'Менять можно только `daily`, только в `planned`, только на дату позже сегодняшней.',
      'Сегодняшняя уборка уже в работе; после выезда слот не нужен.',
      'PATCH ищет задачу через join с броней текущего пользователя: чужая задача возвращает 404.',
    ], [
      'Гость управляет не всем расписанием, а только будущими ежедневными уборками своего проживания.',
      'DND означает не беспокоить и попадает в отдельный блок админки.',
      'Checkout выполняется после выезда без выбора времени гостем.',
    ], { visual: 'services' }),
    codeSlide('Расписание дня: задачи, срочные выезды и DND', 'backend/app/housekeeping.py', 69, String.raw`
def day_board(db: Session, day: date) -> dict[str, object]:
    tasks = db.scalars(
        select(HousekeepingTask)
        .join(Booking)
        .where(HousekeepingTask.date == day, Booking.status == BookingStatus.CONFIRMED)
        .options(joinedload(HousekeepingTask.room), joinedload(HousekeepingTask.booking))
        .order_by(HousekeepingTask.id)
    ).all()
    arrivals = set(
        db.scalars(select(Booking.room_id).where(Booking.status == BookingStatus.CONFIRMED, Booking.check_in == day))
    )
    rows = [
        {
            "id": task.id,
            "date": task.date,
            "kind": task.kind,
            "slot": task.slot,
            "status": task.status,
            "done_at": task.done_at,
            "room": task.room,
            "booking": task.booking,
            "arrival_today": task.kind == HousekeepingKind.CHECKOUT and task.room_id in arrivals,
        }
        for task in tasks
    ]

    checkout = sorted(
        (row for row in rows if row["kind"] == HousekeepingKind.CHECKOUT), key=lambda row: not row["arrival_today"]
    )
    daily = [row for row in rows if row["kind"] == HousekeepingKind.DAILY]
    orders = db.scalars(
        orders_select(day).where(
            Service.category == ServiceCategory.HOUSEKEEPING, ServiceOrder.status != OrderStatus.CANCELLED
        )
    ).all()
    return {
        "date": day,
        "checkout": checkout,
        "daily": {slot.value: [row for row in daily if row["slot"] == slot] for slot in DAILY_SLOTS},
        "dnd": [row for row in daily if row["slot"] == HousekeepingSlot.DND],
        "orders": list(orders),
    }
`, {
      72: 'Читаются задачи выбранного дня только из confirmed броней.',
      75: 'Связи room и booking загружаются заранее для отображения.',
      80: 'arrivals — номера с новым подтверждённым заездом сегодня.',
      92: 'arrival_today помечает срочную уборку после выезда перед новым заездом.',
      99: 'Стабильная сортировка поднимает срочные checkout в начало.',
      108: 'Ответ группирует checkout, слоты daily, DND и дополнительные заказы уборки.',
    }, [
      'Day board собирает готовый объект для экрана администратора.',
      'Сначала показываются выезды, причём номера с новым заездом сегодня идут первыми.',
      'Daily делится на три слота, DND отделён, а заказы дополнительной уборки добавляются внизу.',
    ], 'Это ещё один агрегирующий ответ для экрана: сервер сам группирует работу дня, а Vue только выводит готовые секции.'),
    shotSlide('Админка уборки: рабочая доска дня', '25-admin-housekeeping', [
      'Дата по умолчанию — сегодня по времени отеля; можно посмотреть другой день.',
      'Отдельные секции: после выезда, утро, день, вечер, DND и заказы уборки.',
      '«Выполнено» ставит `done_at`; «Пропущено» — `skipped`.',
      'Администратор может исправить ошибочную отметку: done и skipped меняются друг на друга.',
    ], [
      'На доске видна вся работа по уборке за выбранный день.',
      'При отметке выполнено сервер записывает время done at. При пропуске оно очищается.',
      'Здесь сознательно нет строгой необратимой машины: сотрудник может исправить случайно нажатый статус.',
    ]),
    slide('Отмена брони: что происходит с обслуживанием', [
      '`delete_planned_tasks` удаляет только будущие задачи в `planned`.',
      'Выполненные и пропущенные уборки остаются историей.',
      '`cancel_open_orders` отменяет заказы `new` и `accepted` от имени system.',
      'Выполненные заказы остаются; `services_total` в любом случае не считает cancelled.',
      'Все эти изменения и статус брони фиксируются одной транзакцией.',
    ], [
      'Отмена подтверждённой брони запускает согласованную очистку будущей работы.',
      'При этом история не переписывается: то, что уже выполнено или пропущено, сохраняется.',
      'Благодаря общему commit невозможна ситуация, когда бронь отменена, а будущие заказы случайно остались активными из-за частичного сбоя.',
    ], { visual: 'services' }),
    quizSlide('Проверка: услуги и уборки', [
      { q: 'Какие задачи создаёт бронь на одну ночь?', o: ['Только daily', 'Только checkout', 'Две daily'], a: 1, w: 'Daily лежат строго между заездом и выездом; их здесь нет.' },
      { q: 'Почему заказ хранит unit_price?', o: ['Как снимок цены на момент заказа', 'Чтобы менялся с каталогом', 'Для входа'], a: 0, w: 'Изменение прайса не переписывает историю.' },
      { q: 'Что можно выбрать для будущей daily?', o: ['Только утро', 'Утро, день, вечер или DND', 'Любой статус брони'], a: 1, w: 'Задача должна быть planned и датой позже сегодняшней.' },
      { q: 'Кто переводит accepted в done?', o: ['Гость', 'Администратор', 'Nuxt'], a: 1, w: 'Гость может отменить только new.' },
      { q: 'Что происходит с accepted при отмене брони?', o: ['Становится done', 'Отменяется системой', 'Остаётся активным'], a: 1, w: 'cancel_open_orders снимает new и accepted.' },
    ]),
    slide('Практика: проследи связь двух ролей', [
      'В кабинете Анны открой текущую бронь и изучи форму заказа и уборки.',
      'В админке найди те же заказы по дате и статусу.',
      'Сопоставь задачу daily на экране гостя и в доске администратора.',
      'Не меняя данные, составь на бумаге расписание для брони на четыре ночи.',
    ], 'Для четырёх ночей должно получиться три ежедневные уборки между датами и одна после выезда. Сверь это правило с циклом create stay tasks.', { visual: 'services', checklist: ['Найдена форма заказа', 'Найдена админская очередь', 'Сопоставлены слоты двух ролей', 'Рассчитано расписание четырёх ночей'] }),
  ],
})
