lesson({
  id: 'tests',
  short: '12 Тесты',
  title: '12 · Тесты, чтение чужого проекта и собственные изменения',
  slides: [
    heroSlide('Проверяем и развиваем проект', '344 backend-тестов, изолированная база, границы правил, гонки, миграции и пошаговые рецепты собственных функций.', ['pytest', 'TestClient', 'parametrize', 'savepoint', 'Alembic'], 'Финальный урок показывает, как проект доказывает своё поведение тестами и как безопасно добавить в него собственное изменение.'),
    slide('Зачем проекту автотесты', [
      'Тест вызывает поведение и проверяет результат через `assert`, а не через ручной просмотр.',
      'Правила с множеством границ удобно записывать таблицей параметров.',
      'API-тест проверяет не только успех, но и права, статусы, JSON, журнал и письма.',
      'При изменении кода тест показывает, какое старое обещание случайно сломалось.',
    ], [
      'Вручную легко проверить один счастливый путь и забыть границы.',
      'Тесты Kivana проверяют точные пороги, запрещённые переходы, чужие брони, параллельные конфликты, сроки и тексты писем.',
      'Это особенно важно для денег и дат, где ошибка на один день или один рубль уже меняет смысл.',
    ], { visual: 'tests' }),
    codeSlide('Изоляция: отдельная база до импорта приложения', 'backend/conftest.py', 8, String.raw`
MAIN_DATABASE_URL = os.environ.get("DATABASE_URL", "postgresql+psycopg://kivana:kivana@localhost:5432/kivana")
TEST_DATABASE_NAME = "kivana_test"
os.environ["DATABASE_URL"] = (
    make_url(MAIN_DATABASE_URL).set(database=TEST_DATABASE_NAME).render_as_string(hide_password=False)
)
os.environ["MAIL_BACKEND"] = "memory"
os.environ["SEED_DEMO"] = "false"

import pytest  # noqa: E402
from alembic import command  # noqa: E402
from alembic.config import Config  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import create_engine, select, text  # noqa: E402
from sqlalchemy.orm import Session  # noqa: E402

import seed  # noqa: E402
from app import mail  # noqa: E402
from app.booking_rules import calculate_price  # noqa: E402
from app.database import engine, get_db  # noqa: E402
from app.main import app  # noqa: E402
`, {
      10: 'Берётся рабочий URL, но database заменяется на kivana_test.',
      12: 'Переменная назначается до import app: database.py читает её при импорте.',
      15: 'Письма складываются в mail.outbox вместо отправки.',
      17: 'Демо-брони не занимают даты и не влияют на ожидания.',
      19: 'noqa:E402 объясняет линтеру намеренный поздний импорт.',
    }, [
      'Порядок в этом файле критичен.',
      'Если сначала импортировать приложение, engine уже запомнит рабочую базу, и тесты окажутся опасны.',
      'Фикстура test database создаёт тестовую базу при необходимости, применяет те же миграции и запускает сид без демо.',
    ], 'Каждый прогон работает с kivana test, а не с kivana. Это первый уровень безопасности тестов.'),
    codeSlide('Изоляция каждого теста: транзакция и savepoint', 'backend/conftest.py', 59, String.raw`
@pytest.fixture(autouse=True)
def db() -> Iterator[Session]:
    connection = engine.connect()
    transaction = connection.begin()
    session = Session(bind=connection, join_transaction_mode="create_savepoint", autoflush=False)

    def override_get_db() -> Session:
        return session

    app.dependency_overrides[get_db] = override_get_db
    for limiter in booking_limiters + login_limiters + account_limiters:
        limiter.hits.clear()
    mail.outbox.clear()

    yield session

    app.dependency_overrides.clear()
    session.close()
    transaction.rollback()
    connection.close()
`, {
      59: 'autouse=True подключает изоляцию к каждому тесту автоматически.',
      66: 'Открывается внешняя транзакция.',
      68: 'create_savepoint превращает commit приложения в сохранение точки внутри неё.',
      73: 'FastAPI получает ту же Session вместо обычной get_db.',
      74: 'Счётчики запросов и письма очищаются между тестами.',
      78: 'yield передаёт управление тесту.',
      82: 'После теста внешняя транзакция откатывается со всеми изменениями.',
    }, [
      'Тесты не зависят от порядка и не удаляют таблицы вручную.',
      'Commit внутри endpoint не делает данные постоянными за пределами внешней транзакции.',
      'После теста база возвращается к состоянию сразу после справочного сида.',
    ], 'Savepoint позволяет приложению вызывать commit как обычно, но после теста rollback всё равно возвращает чистое состояние.'),
    codeSlide('Чистые правила: таблица случаев вместо повторов', 'backend/tests/test_booking_rules.py', 45, String.raw`
@pytest.mark.parametrize(
    ("overrides", "expected"),
    [
        ({}, CONFIRMED),
        ({"crm_status": CrmStatus.BLOCKED}, Decision(BookingStatus.DECLINED, [Reason.CLIENT_BLOCKED])),
        (
            {"crm_status": CrmStatus.BLOCKED, "has_comment": True, "nights": AUTO_CONFIRM_MAX_NIGHTS + 1},
            Decision(BookingStatus.DECLINED, [Reason.CLIENT_BLOCKED]),
        ),
        ({"has_pending_conflict": True}, review(Reason.PENDING_CONFLICT)),
        ({"nights": AUTO_CONFIRM_MAX_NIGHTS + 1}, review(Reason.LONG_STAY)),
        ({"nights": AUTO_CONFIRM_MAX_NIGHTS}, CONFIRMED),
        ({"total": AUTO_CONFIRM_MAX_TOTAL + 1}, review(Reason.HIGH_TOTAL)),
        ({"total": AUTO_CONFIRM_MAX_TOTAL}, CONFIRMED),
        ({"total": AUTO_CONFIRM_MAX_TOTAL + 1, "has_completed_stay": True}, CONFIRMED),
        ({"check_in": TODAY}, review(Reason.SAME_DAY)),
        ({"check_in": TODAY + timedelta(days=AUTO_CONFIRM_MAX_LEAD_DAYS + 1)}, review(Reason.FAR_FUTURE)),
        ({"check_in": TODAY + timedelta(days=AUTO_CONFIRM_MAX_LEAD_DAYS)}, CONFIRMED),
        ({"has_comment": True}, review(Reason.HAS_COMMENT)),
    ],
    ids=[
        "auto_ok",
        "client_blocked",
        "decline_wins_over_review",
        "pending_conflict",
        "long_stay",
        "max_nights_is_still_auto",
        "high_total",
        "max_total_is_still_auto",
        "high_total_with_completed_stay",
        "same_day",
        "far_future",
        "max_lead_is_still_auto",
        "has_comment",
    ],
)
def test_decide_rules(overrides: dict[str, object], expected: Decision) -> None:
    assert decide(**facts(**overrides)) == expected
`, {
      45: 'parametrize запускает одну функцию для каждой пары вход/ожидание.',
      48: 'Базовый факт без отклонений должен автоподтверждаться.',
      49: 'Блокировка даёт declined.',
      55: 'Порог+1 уже ручной разбор.',
      56: 'Ровно порог всё ещё автоподтверждение: проверяется граница.',
      58: 'Завершённое проживание меняет правило high_total.',
      81: 'facts создаёт обычную заявку и меняет только исследуемые факты.',
      82: 'Сравнивается весь Decision, включая список причин.',
    }, [
      'Табличный тест идеален для decide, потому что функция не требует базы.',
      'Особенно важны пары «порог» и «порог плюс один». Они ловят ошибку больше против больше или равно.',
      'Отдельный тест собирает сразу несколько причин и проверяет их порядок.',
    ], 'Это читаемая спецификация в форме теста. По таблице видно поведение правил даже без чтения реализации.'),
    codeSlide('API-тест: ответ, цена, письмо и два события', 'backend/tests/test_bookings.py', 173, String.raw`
def test_short_stay_is_confirmed_automatically_with_one_mail(guest_client: TestClient, guest: User) -> None:
    response = guest_client.post("/api/bookings", json=booking_payload(nights=2))
    assert response.status_code == 201
    body = response.json()
    assert (body["status"], body["display_status"]) == ("confirmed", "confirmed")
    assert body["reasons"] == [REASON_TEXTS[Reason.AUTO_OK]]
    assert (body["nights"], body["price_per_night"], body["discount"], body["total_price"]) == (2, 4500, 0, 9000)
    assert "reason_codes" not in body
    assert sent() == [(guest.email, "Бронь подтверждена — Kivana")]

    events = guest_client.get(f"/api/account/bookings/{body['id']}").json()["events"]
    assert [(event["from_status"], event["to_status"], event["actor"]) for event in events] == [
        (None, "pending", "guest"),
        ("pending", "confirmed", "system"),
    ]
`, {
      174: 'TestClient вызывает настоящий FastAPI через HTTP-интерфейс.',
      175: 'Проверяется HTTP 201.',
      178: 'Проверяются итоговый и отображаемый статус.',
      179: 'Точная сумма: 2 × 4500 = 9000 без скидки.',
      180: 'Гость не должен получать внутренние reason_codes.',
      182: 'Одно письмо — об итоговом подтверждении.',
      184: 'Отдельный GET проверяет журнал: создание гостем и решение системой.',
    }, [
      'Это сквозной backend-тест: запрос проходит схему, роутер, базу, доменные правила и сериализацию.',
      'Проверяется не только статус ответа, но и побочные эффекты.',
      'Благодаря memory-почте можно доказать, что письмо одно, хотя события два.',
    ], 'Хороший тест проверяет обещание целиком. Здесь это цена, отсутствие внутренних кодов, одно письмо и правильная история.'),
    codeSlide('Гонка: проигравший запрос не оставляет частичных данных', 'backend/tests/test_bookings.py', 256, String.raw`
def test_auto_confirm_race_returns_409_without_partial_data(
    guest_client: TestClient,
    make_booking: MakeBooking,
    make_user: MakeUser,
    monkeypatch: pytest.MonkeyPatch,
    db: Session,
) -> None:
    make_booking(day(10), day(12), status=BookingStatus.CONFIRMED, user=make_user("rival@example.com"))
    db.commit()
    monkeypatch.setattr(bookings_router, "dates_taken", lambda *args: False)
    before = counts(db)

    response = guest_client.post("/api/bookings", json=booking_payload())

    assert response.status_code == 409
    assert response.json()["detail"] == "Эти даты только что заняли — выберите другие"
    assert counts(db) == before
    assert mail.outbox == []
`, {
      263: 'Конфликтующая confirmed создаётся заранее другим клиентом.',
      265: 'Commit фиксирует подготовку, чтобы внутренний rollback запроса её не удалил.',
      267: 'dates_taken подменяется False, имитируя момент, когда предварительная проверка ещё не видела конкурента.',
      270: 'Ограничение EXCLUDE всё равно должно остановить запись.',
      274: 'Число броней и событий не изменилось: частичного результата нет.',
      275: 'Писем о несостоявшейся брони нет.',
    }, [
      'Тест не запускает настоящие потоки: он воспроизводит опасный момент подменой предварительной проверки.',
      'База получает конфликт на flush, и API должен ответить 409.',
      'Проверка counts и outbox доказывает атомарность и отсутствие ложного письма.',
    ], 'Это сильный тест архитектурной гарантии: даже если ранняя проверка ошиблась из-за гонки, база и транзакция защищают результат.'),
    slide('Время и лимиты тоже проверяются', [
      '`monkeypatch.setattr(hotel_time, "hotel_now", lambda: moment)` переводит часы всего приложения.',
      'Тест дедлайна проверяет минуту до, ровно дедлайн и минуту после.',
      'Отдельные случаи проверяют московскую полночь против UTC и полуоткрытые даты.',
      'Перед каждым тестом очищаются `limiter.hits`, поэтому 429 одного теста не мешает другому.',
    ], [
      'Время нельзя надёжно тестировать реальными часами: запуск завтра дал бы другой результат.',
      'Поэтому hotel now подменяется на модуле. Именно поэтому код вызывает hotel time точка hotel today, а не импортирует функцию по имени.',
      'Граница дедлайна проверяется в обе стороны, включая точное равенство.',
    ], { visual: 'tests' }),
    slide('Запуск всей проверки и сборки', [
      '`docker compose exec backend pytest` — все backend-тесты в отдельной базе.',
      '`docker compose exec backend pytest -q` — короткий вывод; `-k имя` — выбор по подстроке.',
      '`docker compose exec frontend npm run build` — production-сборка Nuxt.',
      'Тесты требуют живой PostgreSQL и право создать `kivana_test`; тестовая база после прогона остаётся.',
      'Frontend не имеет автотестов: страницы и адаптивность проверяются в браузере отдельно.',
    ], [
      'Запусти полный pytest из корня проекта через работающий контейнер backend.',
      'Для одной области используй минус k, например booking rules. Но перед завершением изменения нужен полный прогон.',
      'Production-сборка Nuxt дополнительно проверяет, что frontend собирается, хотя это не заменяет поведенческие тесты.',
    ], { term: ['$|docker compose exec backend pytest', '344 passed', '', '$|docker compose exec backend pytest -q -k booking_rules', '$|docker compose exec frontend npm run build', 'Nuxt production build completed'] }),
    slide('Рецепт изменения №1: новое поле номера', [
      '1. Добавь колонку в `Room` в `models.py`.',
      '2. Создай миграцию Alembic с `--rev-id 0006`, проверь `down_revision=0005` и default для существующих строк.',
      '3. Добавь поле в `RoomOut` и при редактировании — в `RoomIn`.',
      '4. Обнови `seed.py`, TypeScript `Room`, карточку/страницу и форму администратора.',
      '5. Примени миграцию, проверь `alembic check`, тесты и реальный экран.',
    ], [
      'Новое поле проходит весь стек. Недостаточно добавить его только в модель или только в интерфейс.',
      'Для not null в существующей таблице нужен default или поэтапная миграция, иначе старые строки не смогут её принять.',
      'Сид наполнит новые базы, а существующие записи заполнит миграция или администратор.',
    ], { visual: 'layers', checklist: ['Модель и миграция', 'Pydantic-схемы', 'Seed и TypeScript', 'Vue-отображение и форма', 'Миграция, тесты и экран проверены'] }),
    slide('Рецепт изменения №2: новое правило авто-решения', [
      'Добавь код в `Reason` и русский текст в `REASON_TEXTS`.',
      'Если нужен новый факт, добавь именованный аргумент `decide` и собери его в `submit_booking`.',
      'Добавь условие в порядке отказ → причины разбора → подтверждение; реши поведение для VIP.',
      'Порог настройки добавь в код, Compose, `.env.example` и документацию.',
      'Добавь табличные и сквозной API-тесты; frontend менять не нужно: он получает готовые `reasons`.',
    ], [
      'Например, правило «заезд в выходные на ручной разбор» требует только факта check in, который уже есть.',
      'Новый Reason без текста уронит test every reason has text. Это пример теста, который защищает полноту словаря.',
      'Сам decide остаётся чистым. Все факты из базы по-прежнему собирает submit booking.',
    ], { visual: 'booking' }),
    slide('Рецепт изменения №3: новый endpoint без нарушения архитектуры', [
      'Выбери существующий роутер по смыслу; новый файл подключи в `main.py`.',
      'Назначь доступ и rate limit, схему Pydantic, `response_model` и русские `HTTPException`.',
      'Для действия возьми блокировку, измени домен через общую функцию и один раз сделай commit.',
      'Чужой ресурс ищи с условием владельца; гоночные инварианты выноси в ограничения базы.',
      'Проверь успех, каждый код ошибки, анонима, гостя и администратора; обнови типы и документацию.',
    ], [
      'Архитектура проекта держится на повторяемых правилах.',
      'Не меняй статус напрямую и не ставь письмо о переходе в новом роутере: это уже умеет change status.',
      'Если endpoint показывает или меняет брони, не забудь ленивую просрочку и её транзакционную связь с действием.',
    ], { visual: 'layers' }),
    slide('Границы учебной версии перед публичным запуском', [
      'Замени публичные демо-пароли, отключи `SEED_DEMO`, настрой рабочую почту и HTTPS с `COOKIE_SECURE=true`.',
      'Dev-серверы, reload и лимиты в памяти требуют production-архитектуры; для нескольких процессов нужен общий Redis.',
      'Нужны резервные копии PostgreSQL, мониторинг и очередь писем с повторными попытками.',
      'В документации `docs/09-tech-debt.md` перечислены также мелкие долги доступности, CI и тестов frontend.',
    ], [
      'Учебный проект уже содержит серьёзные механизмы корректности, но публичный запуск добавляет эксплуатационные требования.',
      'Самое важное: сменить демо-настройки, включить настоящую почту, защитить соединение и сделать резервные копии.',
      'Техдолг не скрыт: отдельный документ перечисляет ограничения и условия, при которых их нужно закрывать.',
    ], { visual: 'stack' }),
    quizSlide('Финальная проверка курса', [
      { q: 'Почему переменные тестов задаются до import app?', o: ['Для красоты', 'Модули читают DATABASE_URL при импорте', 'Чтобы изменить CSS'], a: 1, w: 'Иначе engine подключится к рабочей базе.' },
      { q: 'Что делает rollback после теста?', o: ['Удаляет сервер', 'Возвращает базу к состоянию до теста', 'Применяет миграции'], a: 1, w: 'Внутренние commit были savepoint внутри внешней транзакции.' },
      { q: 'Что должно произойти при конфликте EXCLUDE?', o: ['201 и письмо', '409, откат и никаких писем', 'Две confirmed'], a: 1, w: 'Тест специально проверяет отсутствие частичных данных.' },
      { q: 'Достаточно ли добавить поле в models.py?', o: ['Да', 'Нет, нужны миграция, схемы, типы и UI', 'Только на телефоне'], a: 1, w: 'Поле проходит весь стек.' },
      { q: 'Куда добавлять новое чистое авто-правило?', o: ['В CSS', 'В decide и табличные тесты', 'Прямо в том PostgreSQL'], a: 1, w: 'Факты собирает submit_booking, тексты идут в REASON_TEXTS.' },
    ]),
    slide('Теперь у тебя есть карта всего проекта', [
      'Экран → Vue страница/компонент → `useFetch/$fetch` → Nitro proxy.',
      'FastAPI роутер → Pydantic → доменный модуль → SQLAlchemy → PostgreSQL.',
      'Бронь → цена и decide → change_status → журнал, письмо, уборки и заказы.',
      'Изменение → миграция и типы → тесты → сборка → ручная проверка реального сценария.',
      'К курсу прилагаются 32 скриншота и все аннотированные листинги в отдельном сборнике.',
    ], [
      'Финиш. Ты прошёл проект от запуска и пользовательских функций до транзакций, тестов и правил расширения.',
      'Теперь при чтении любого файла начинай с его границы: что входит, что выходит и какой следующий модуль вызывается.',
      'Вернись к интересующему уроку через верхнее меню, открой сборник листингов и повтори практические чек-листы в запущенном проекте.',
    ], { visual: 'request', checklist: ['Я могу запустить проект', 'Я могу проследить HTTP-запрос', 'Я понимаю жизненный цикл брони', 'Я знаю, как добавить изменение', 'Я могу запустить проверки'] }),
  ],
})
