lesson({
  id: 'booking',
  short: '06 Бронь',
  title: '06 · Сердце проекта: цена, промокоды, авто-решения и статусы',
  slides: [
    heroSlide('Жизненный цикл бронирования', 'От живой котировки до авто-решения, журнала, письма, отмены и каскадных действий. Главный алгоритм проекта — построчно.', ['calculate_price', 'decide()', 'TRANSITIONS', 'change_status'], 'Шестой урок — центральный алгоритм Kivana. Здесь сходятся цена, промокод, CRM, доступность дат, права, транзакции и письма.'),
    slide('Карта алгоритма: три уровня проверок', [
      'Vue формирует удобный ввод и не даёт отправить заявку без доступной котировки.',
      'Pydantic проверяет сам запрос: даты, горизонт 365 дней, до 30 ночей, гостей, телефон.',
      'Роутер проверяет базу: номер, вместимость, занятые даты, лимит pending и промокод.',
      '`submit_booking` считает цену, собирает факты и вызывает чистую функцию `decide`.',
    ], [
      'Создание брони проходит несколько независимых слоёв.',
      'Форма отвечает за удобство. Pydantic — за формально правильные данные. Роутер — за текущее состояние базы. Доменная функция — за решение.',
      'Даже если кто-то обойдёт браузерную форму, сервер повторит все важные проверки.',
    ], { visual: 'layers' }),
    codeSlide('Цена: один расчёт для экрана и сохранения', 'backend/app/booking_rules.py', 59, String.raw`
@dataclass(frozen=True)
class Price:
    nights: int
    price_per_night: int
    subtotal: int
    discount: int
    total: int


def promo_discount(promo: Promo, subtotal: int) -> int:
    if promo.kind == PromoKind.PERCENT:
        return min(subtotal * promo.value // 100, subtotal * PROMO_MAX_PERCENT // 100)
    return min(promo.value, subtotal)


def calculate_price(price_per_night: int, check_in: date, check_out: date, promo: Promo | None = None) -> Price:
    nights = (check_out - check_in).days
    subtotal = nights * price_per_night
    discount = promo_discount(promo, subtotal) if promo else 0
    return Price(nights, price_per_night, subtotal, discount, subtotal - discount)
`, {
      59: 'frozen=True делает объект результата неизменяемым.',
      68: 'Процентная скидка ограничена PROMO_MAX_PERCENT, по умолчанию 50%.',
      73: 'Фиксированная скидка не превышает subtotal; итог не уходит в минус.',
      76: 'Одну функцию вызывают и quote_room, и submit_booking.',
      81: 'Разность объектов date даёт timedelta; .days — число ночей.',
    }, [
      'Цена до скидки — ночи, умноженные на тариф. Все значения целые рубли.',
      'Dataclass собирает ночи, тариф, subtotal, скидку и total в один результат.',
      'Поскольку форма и создание используют один расчёт, гость видит именно ту сумму, которая сохранится.',
    ], 'Пример: три ночи по шесть тысяч восемьсот дают двадцать тысяч четыреста. Промокод на десять процентов вычитает две тысячи сорок, итог восемнадцать тысяч триста шесть.'),
    codeSlide('Промокод: сначала владелец, потом условия', 'backend/app/booking_rules.py', 87, String.raw`
def promo_refusal(
    promo: Promo, *, user_id: int | None, room_id: int, nights: int, today: date, in_use: bool
) -> str | None:
    if promo.user_id is not None and promo.user_id != user_id:
        return "Этот промокод недоступен для вашего аккаунта"
    if not promo.is_active:
        return "Акция больше не действует"
    if today < promo.valid_from:
        return f"Акция начнётся {promo.valid_from:%d.%m.%Y}"
    if today > promo.valid_to:
        return f"Срок действия промокода истёк {promo.valid_to:%d.%m.%Y}"
    if nights < promo.min_nights:
        return f"Минимум ночей для этого промокода: {promo.min_nights}"
    if promo.room_id is not None and promo.room_id != room_id:
        return "Промокод действует только для другого номера"
    if in_use:
        return "Этот промокод уже использован в другой брони"
    return None
`, {
      95: 'Чужой персональный код отклоняется первым, не раскрывая остальные условия.',
      95: 'Срок проверяется на день применения, а не на даты проживания.',
      99: 'Акция может требовать минимальное число ночей.',
      101: 'room_id=None означает любой номер; иначе требуется точное совпадение.',
      103: 'in_use приходит из базы: pending и confirmed держат одноразовый код.',
      105: 'None означает, что отказа нет.',
    }, [
      'Функция не ищет акцию и не ходит в базу. Она получает факты и возвращает текст отказа или None.',
      'При создании `find_promo(lock=True)` блокирует строку акции `FOR UPDATE`, поэтому параллельные заявки используют код по очереди.',
      'Отказ и отмена освобождают код, потому что занятыми считаются только pending и confirmed.',
    ], 'Промокод проходит семь условий. Их порядок тоже имеет смысл: сначала скрываем чужую персональную акцию, затем сообщаем остальные причины.'),
    codeSlide('Движок решения: отказ → ручной разбор → подтверждение', 'backend/app/booking_rules.py', 136, String.raw`
def decide(
    *,
    crm_status: str,
    nights: int,
    total: int,
    check_in: date,
    today: date,
    has_comment: bool,
    has_completed_stay: bool,
    has_pending_conflict: bool,
) -> Decision:
    if crm_status == CrmStatus.BLOCKED:
        return Decision(BookingStatus.DECLINED, [Reason.CLIENT_BLOCKED])

    is_vip = crm_status == CrmStatus.VIP
    reasons: list[Reason] = []
    if has_pending_conflict:
        reasons.append(Reason.PENDING_CONFLICT)
    if not is_vip and nights > AUTO_CONFIRM_MAX_NIGHTS:
        reasons.append(Reason.LONG_STAY)
    if not is_vip and total > AUTO_CONFIRM_MAX_TOTAL and not has_completed_stay:
        reasons.append(Reason.HIGH_TOTAL)
    if check_in == today:
        reasons.append(Reason.SAME_DAY)
    if not is_vip and (check_in - today).days > AUTO_CONFIRM_MAX_LEAD_DAYS:
        reasons.append(Reason.FAR_FUTURE)
    if has_comment:
        reasons.append(Reason.HAS_COMMENT)

    if reasons:
        return Decision(BookingStatus.PENDING, reasons)
    return Decision(BookingStatus.CONFIRMED, [Reason.AUTO_OK])
`, {
      136: 'Звёздочка в сигнатуре заставляет передавать все аргументы по имени — меньше случайных перестановок.',
      153: 'Блокировка окончательна: сразу declined, другие причины не собираются.',
      157: 'VIP не отменяет конфликт заявок, заезд сегодня или комментарий.',
      155: 'Дольше AUTO_CONFIRM_MAX_NIGHTS, по умолчанию 7 — ручной разбор.',
      157: 'Большая сумма важна для нового клиента; завершённое проживание снимает этот повод.',
      166: 'Все причины собираются в список, чтобы администратор видел полную картину.',
      170: 'Только пустой список причин позволяет автоподтверждение.',
    }, [
      'Это чистая функция: нет Session, HTTP, писем или скрытого состояния.',
      'Она получает факты и возвращает Decision со статусом и кодами причин.',
      'Табличные тесты вызывают её без базы и проверяют границы порогов и сочетания условий.',
    ], [
      'Порядок решения принципиален.',
      'Сначала окончательный отказ заблокированному. Затем собираются все причины ручной проверки. Если их нет, бронь подтверждается автоматически.',
      'VIP освобождён от длительности, большой суммы и далёкой даты, но не от конфликта, сегодняшнего заезда и комментария.',
    ], { point: 'Правила отделены от базы: decide легко тестировать и рассуждать о ней.' }),
    slide('Все исходы авто-решения на одной карте', [
      '`client_blocked` → declined; гость видит нейтральный текст без внутренней CRM-отметки.',
      '`pending_conflict`, `long_stay`, `high_total`, `same_day`, `far_future`, `has_comment` → pending.',
      '`auto_ok` → confirmed, если ни одно правило ручного разбора не сработало.',
      '`expired` и `dates_taken` выставляют другие системные процессы, не `decide`.',
      'Пороги читаются из окружения при старте backend.',
    ], [
      'Коды причин — компактные машинные ключи. REASON TEXTS превращает их в русские фразы для гостя, писем и админки.',
      'Два кода приходят не из decide: expired ставит ленивая просрочка, а dates taken — каскад после подтверждения другой брони.',
      'Такой список удобно расширять новым правилом и новым текстом.',
    ], { visual: 'booking' }),
    codeSlide('HTTP-граница создания: что проверяет роутер', 'backend/app/routers/bookings.py', 24, String.raw`
@router.post(
    "",
    response_model=GuestBookingOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(limiter) for limiter in booking_limiters],
)
def create_booking(
    payload: BookingCreate,
    background: BackgroundTasks,
    user: User = Depends(require_verified_user),
    db: Session = Depends(get_db),
) -> Booking:
    room = db.get(Room, payload.room_id)
    if room is None:
        raise HTTPException(status_code=404, detail="Номер не найден")
    if not room.is_available:
        raise HTTPException(status_code=400, detail="Этот номер сейчас недоступен для брони")
    if payload.guests > room.capacity:
        raise HTTPException(
            status_code=400,
            detail=f"Максимальное число гостей в номере — {room.capacity}",
        )
    if dates_taken(db, room.id, payload.check_in, payload.check_out):
        raise HTTPException(
            status_code=409,
            detail="Номер уже занят на выбранные даты. Выберите другие даты или другой номер",
        )

    expire_stale_pending(db, background)
    pending_count = db.scalar(
        select(func.count(Booking.id)).where(Booking.user_id == user.id, Booking.status == BookingStatus.PENDING)
    )
    if (pending_count or 0) >= MAX_PENDING_PER_CLIENT:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Заявок на рассмотрении не может быть больше {MAX_PENDING_PER_CLIENT}. "
            "Дождитесь решения по ним или отмените лишние",
        )
`, {
      28: 'Ограничители частоты выполняются до тела обработчика.',
      33: 'Только вошедший пользователь с подтверждённым email.',
      36: 'db.get ищет Room по первичному ключу.',
      46: 'Подтверждённые пересекающиеся даты дают 409.',
      53: 'Просрочка выполняется до лимита и промокода, освобождая старые заявки.',
      57: 'По умолчанию у клиента не больше трёх pending.',
    }, [
      'Роутер читается как цепочка проверок от простых к более сложным.',
      'Сначала существование и продажа номера, затем вместимость и даты. После просрочки считается лимит и проверяется промокод.',
      'Лишь затем вызывается submit booking.',
    ], 'Это HTTP-оркестрация. Возврат 201 означает, что ресурс создан, независимо от того, остался он на разборе или сразу подтвердился.'),
    codeSlide('Финал запроса: решение, письма и один commit', 'backend/app/routers/bookings.py', 64, String.raw`
    promo = None
    if payload.promo_code:
        promo = find_promo(
            db,
            payload.promo_code,
            user=user,
            room=room,
            check_in=payload.check_in,
            check_out=payload.check_out,
            lock=True,
        )

    booking = submit_booking(
        db,
        background,
        user,
        room,
        guest_name=payload.guest_name,
        phone=payload.phone,
        check_in=payload.check_in,
        check_out=payload.check_out,
        guests=payload.guests,
        comment=payload.comment,
        promo=promo,
    )
    if booking.status == BookingStatus.PENDING:
        background.add_task(send_mail, booking_review_mail(booking))
        if ADMIN_NOTIFY_EMAIL:
            background.add_task(send_mail, admin_review_mail(ADMIN_NOTIFY_EMAIL, booking))
    db.commit()
    return booking
`, {
      67: 'lock=True защищает одноразовый промокод от параллельного использования.',
      73: 'submit_booking создаёт объект, журнал и возможный системный переход.',
      86: 'Письмо «на рассмотрении» ставит роутер, потому что итогового перехода не было.',
      90: 'Только здесь фиксируется вся транзакция.',
      97: 'GuestBookingOut сериализует созданную бронь в ответ форме.',
    }, [
      'Для pending есть письмо гостю и необязательное уведомление администратору.',
      'При confirmed или declined письмо уже поставил системный переход, поэтому дубля нет.',
      'Commit стоит после всех изменений, а Background Tasks отправят письма после успешного ответа.',
    ], 'Обрати внимание: функция возвращает один объект Booking, а FastAPI по схеме превращает его в полный JSON для формы.'),
    slide('Машина статусов: разрешены только явные переходы', [
      'Создание: `None → pending` от имени guest.',
      '`pending → confirmed/declined` выполняют system или admin.',
      '`pending → cancelled` могут guest и admin.',
      '`confirmed → cancelled`: гость до дедлайна, администратор до выезда.',
      '`declined` и `cancelled` финальны; обратного или произвольного перехода нет.',
    ], [
      'Машина статусов — это список допустимых состояний и разрешённых путей между ними.',
      'В коде это словарь TRANSITIONS: ключ — пара откуда и куда, значение — множество акторов.',
      'Если сочетания нет, change status возвращает четыреста девять. Роутеры не переписывают статус самостоятельно.',
    ], { visual: 'booking' }),
    codeSlide('Единая точка перехода: проверка и журнал', 'backend/app/booking_lifecycle.py', 94, String.raw`
def change_status(
    db: Session,
    booking: Booking,
    to_status: BookingStatus,
    actor: Actor,
    background: BackgroundTasks,
    *,
    actor_user_id: int | None = None,
    reason_codes: list[Reason] | None = None,
    reason_text: str | None = None,
) -> None:
    from_status = booking.status
    if actor not in TRANSITIONS.get((from_status, to_status), set()):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Это действие недоступно в текущем статусе брони"
        )
    if from_status == BookingStatus.CONFIRMED and to_status == BookingStatus.CANCELLED:
        if actor == Actor.GUEST:
            hotel = load_hotel(db)
            if not guest_can_cancel(booking, hotel):
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"Отмена онлайн недоступна менее чем за {FREE_CANCEL_HOURS} ч до заезда — "
                    f"позвоните нам: {hotel.phone}",
                )
        elif hotel_time.hotel_today() >= booking.check_out:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT, detail="Проживание уже закончилось — отменить бронь нельзя"
            )

    codes = [str(code) for code in reason_codes or []]
    booking.status = to_status
    booking.reason_codes = codes
    booking.reason_text = reason_text
    if to_status in (BookingStatus.CONFIRMED, BookingStatus.DECLINED):
        booking.decided_by = actor
    if to_status == BookingStatus.CANCELLED:
        booking.cancelled_by = actor
        booking.cancelled_at = hotel_time.hotel_now()
    db.add(
        BookingEvent(
            booking=booking,
            from_status=from_status,
            to_status=to_status,
            actor=actor,
            actor_user_id=actor_user_id,
            reason_codes=codes,
            reason_text=reason_text,
        )
    )
    try:
        db.flush()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Эти даты только что заняли — выберите другие"
        ) from None
`, {
      94: 'Все переходы проходят одну функцию: системные, гостевые и административные.',
      111: 'TRANSITIONS.get с пустым set делает неизвестный переход отказом.',
      129: 'Статус и причины меняются вместе.',
      138: 'Журнал создаётся в том же переходе и той же транзакции.',
      152: 'Flush получает id и запускает проверку bookings_no_overlap.',
    }, [
      'До показанного фрагмента есть отдельная проверка дедлайна отмены для гостя и даты выезда для администратора.',
      'После него выполняются связанные действия: уборки, каскад отклонения или отмена заказов.',
      'В реальном файле Integrity Error при flush откатывает запрос и превращается в 409.',
    ], 'Ценность единой функции в том, что невозможно забыть журнал или письмо в отдельном роутере. Правило централизовано.'),
    codeSlide('Каскад подтверждения и отмены', 'backend/app/booking_lifecycle.py', 161, String.raw`
    if to_status == BookingStatus.CONFIRMED:
        create_stay_tasks(db, booking)
        others = overlapping(booking.room_id, booking.check_in, booking.check_out, BookingStatus.PENDING)
        for other in db.scalars(others.with_for_update(skip_locked=True)).all():
            change_status(
                db, other, BookingStatus.DECLINED, Actor.SYSTEM, background, reason_codes=[Reason.DATES_TAKEN]
            )

    if from_status == BookingStatus.CONFIRMED and to_status == BookingStatus.CANCELLED:
        delete_planned_tasks(db, booking)
        cancel_open_orders(db, booking)

    if to_status in STATUS_MAILS:
        background.add_task(send_mail, STATUS_MAILS[to_status](booking))
`, {
      162: 'Подтверждение сразу создаёт ежедневные и выездные уборки.',
      165: 'Другие pending на пересекающиеся даты теряют смысл.',
      166: 'SKIP LOCKED не ждёт строки, которые меняет параллельная транзакция.',
      168: 'Рекурсия ровно один уровень: declined ничего дальше не каскадирует.',
      172: 'Отмена подтверждённой брони удаляет будущие уборки и отменяет открытые заказы.',
      176: 'Письмо соответствует итоговому статусу.',
    }, [
      'Подтверждение влияет на другие заявки: даты теперь заняты, поэтому конкурирующие pending отклоняются системой.',
      'Отмена не стирает выполненную историю: удаляются запланированные уборки, а выполненные остаются.',
      'Новые и принятые заказы отменяются, выполненные тоже остаются в истории.',
    ], 'Это доменная согласованность. Статус брони, расписание и заказы меняются как одна логическая операция.'),
    codeSlide('Создание: сначала pending, затем системное решение', 'backend/app/booking_lifecycle.py', 201, String.raw`
    today = hotel_time.hotel_today()
    price = calculate_price(room.price_per_night, check_in, check_out, promo)
    has_completed_stay = db.scalar(
        select(
            exists().where(
                Booking.user_id == user.id,
                Booking.status == BookingStatus.CONFIRMED,
                Booking.check_out <= today,
            )
        )
    )
    has_pending_conflict = db.scalar(select(overlapping(room.id, check_in, check_out, BookingStatus.PENDING).exists()))
    decision = decide(
        crm_status=user.crm_status,
        nights=price.nights,
        total=price.total,
        check_in=check_in,
        today=today,
        has_comment=comment is not None,
        has_completed_stay=bool(has_completed_stay),
        has_pending_conflict=bool(has_pending_conflict),
    )

    booking = Booking(
        user=user,
        room=room,
        guest_name=guest_name,
        phone=phone,
        check_in=check_in,
        check_out=check_out,
        guests=guests,
        comment=comment,
        nights=price.nights,
        price_per_night=price.price_per_night,
        discount=price.discount,
        total_price=price.total,
        promo=promo,
    )
    db.add(booking)
    on_review = decision.status == BookingStatus.PENDING
    change_status(
        db,
        booking,
        BookingStatus.PENDING,
        Actor.GUEST,
        background,
        actor_user_id=user.id,
        reason_codes=decision.reasons if on_review else [],
    )
    if not on_review:
        change_status(db, booking, decision.status, Actor.SYSTEM, background, reason_codes=decision.reasons)
    return booking
`, {
      202: 'Расчёт выполнен до создания строки и использует уже проверенный promo.',
      203: 'Завершённое проживание — факт из базы для правила high_total.',
      208: 'Пересекающаяся pending — отдельный факт для pending_conflict.',
      209: 'decide получает только собранные значения.',
      220: 'В бронь копируются поля Price — исторический снимок.',
      228: 'Создание всегда записывается как guest → pending.',
      230: 'При автоматическом исходе добавляется второй системный переход.',
    }, [
      'Фрагмент показывает сборку фактов, создание строки со снимком цены и два последовательных перехода.',
      'При авто-подтверждении в журнале будет два события, а письмо одно — о подтверждении.',
      'При ручном разборе остаётся одно событие создания с причинами pending.',
    ], 'Заявка всегда рождается в pending. Это даёт единый журнал: создание гостем, затем решение системы или администратора.'),
    slide('Ленивая просрочка: без фонового планировщика', [
      '`expire_stale_pending` ищет `pending` с `check_in < hotel_today()` и отклоняет с `expired`.',
      'Вызывается при чтении списков, карточек и действиях с бронями.',
      'Повторный вызов ничего не меняет: функция идемпотентна.',
      '`FOR UPDATE SKIP LOCKED` позволяет не ждать параллельно изменяемые строки.',
      'Пока никто не обращается к системе, старая запись формально остаётся pending.',
    ], [
      'В проекте нет cron или Celery. Просрочка выполняется при следующем релевантном обращении.',
      'Для учебной гостиницы это простой компромисс: не нужен отдельный процесс, но изменение происходит не ровно в полночь, а при первом запросе после даты.',
      'Заявка на сегодняшний заезд ещё не просрочена: у администратора есть этот день.',
    ], { visual: 'booking' }),
    slide('Отмена гостем: время считает сервер', [
      'Дедлайн = дата заезда + `hotel.check_in_time` − `FREE_CANCEL_HOURS` (48 часов).',
      'Pending можно отменить в любой момент; confirmed — только до дедлайна.',
      'После него API отвечает 409 и просит позвонить; администратор может отменить до выезда.',
      'Чужая бронь ищется с `owner_id` и выглядит как 404.',
      'Ответ содержит `can_cancel` и `cancel_deadline`, поэтому интерфейс показывает кнопку по тому же правилу.',
    ], [
      'Пример: заезд десятого в четырнадцать часов. Минус сорок восемь часов — дедлайн восьмого в четырнадцать ноль ноль.',
      'Позже гость видит телефон отеля, а не неработающую кнопку.',
      'Проверка времени на backend обязательна: клиентские часы и скрытая кнопка не являются гарантией.',
    ], { visual: 'booking' }),
    quizSlide('Проверка: главный алгоритм', [
      { q: 'Кто вызывает calculate_price?', o: ['Только форма', 'Котировка и создание брони', 'Только админка'], a: 1, w: 'Общая функция гарантирует одинаковую сумму.' },
      { q: 'Что получит VIP за комментарий к заявке?', o: ['Автоподтверждение', 'Ручной разбор', 'Всегда отказ'], a: 1, w: 'VIP не отменяет has_comment, same_day и pending_conflict.' },
      { q: 'Когда создаются уборки?', o: ['При открытии каталога', 'При переходе в confirmed', 'При регистрации'], a: 1, w: 'create_stay_tasks вызывается в change_status.' },
      { q: 'Почему при автоподтверждении два события, но одно письмо?', o: ['Создание письма не шлёт, итоговый переход шлёт', 'Почта сломана', 'Первое событие удаляется'], a: 0, w: 'Журнал и письма имеют разные правила.' },
      { q: 'Когда срабатывает ленивая просрочка?', o: ['Только по расписанию', 'При следующем релевантном обращении', 'Никогда'], a: 1, w: 'Отдельного планировщика нет.' },
    ]),
    slide('Практика: три разных исхода', [
      'Обычная будущая бронь без комментария — ожидай `confirmed` и `auto_ok`.',
      'Та же форма с комментарием — ожидай `pending` и причину ручной проверки.',
      'Длинное проживание обычного и VIP-клиента — сравни решения.',
      'В админке открой историю и проследи актора, коды и письма.',
    ], 'Для практики используй тестовую копию данных и не занимай реальные даты, которые понадобятся другим сценариям. Самое полезное — сравнить журнал автоподтверждения и ручного разбора.', { visual: 'booking', checklist: ['Получено автоподтверждение', 'Получен pending с причиной', 'Сравнён VIP', 'Найдены события в админке'] }),
  ],
})
