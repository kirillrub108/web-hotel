lesson({
  id: 'backend',
  short: '03 FastAPI',
  title: '03 · Backend с нуля: Python, FastAPI, Pydantic и роутеры',
  slides: [
    heroSlide('Backend: от функции Python до JSON API', 'FastAPI, Uvicorn, зависимости, схемы Pydantic, SQL-запросы и понятные ошибки — на коде каталога и создания брони.', ['Python 3.12', 'FastAPI', 'Pydantic v2', 'Uvicorn'], 'Третий урок посвящён backend. Начнём с назначения каждого пакета и дойдём до полного обработчика HTTP-запроса.'),
    slide('Что делает каждый backend-пакет', [
      'Python — язык всей серверной логики; аннотации `str`, `int`, `date` описывают типы.',
      'FastAPI собирает HTTP-маршруты, зависимости, проверку данных и OpenAPI.',
      'Uvicorn — ASGI-сервер: принимает сетевые соединения и вызывает приложение FastAPI.',
      'Pydantic превращает входной JSON в проверенные объекты и ограничивает выходные поля.',
      'SQLAlchemy строит SQL и отображает строки таблиц на Python-объекты.',
    ], [
      'FastAPI — не сервер сам по себе, а веб-фреймворк. Uvicorn принимает сетевые запросы и передаёт их приложению по стандарту ASGI.',
      'Pydantic отвечает за данные на границе. SQLAlchemy отвечает за разговор с базой. FastAPI соединяет эти части с HTTP.',
      'Такое разделение позволяет тестировать правила отдельно от транспорта и базы.',
    ], { visual: 'layers' }),
    codeSlide('Точка входа: приложение и реестр роутеров', 'backend/app/main.py', 1, String.raw`
import logging

from fastapi import FastAPI

from app.routers import account, admin, admin_crm, admin_rooms, admin_services, auth, bookings, hotel, rooms, services

logging.basicConfig(level=logging.INFO, format="%(levelname)s:     %(name)s: %(message)s")

app = FastAPI(
    title="API гостиницы Kivana",
    description="JSON API сайта гостиницы: данные отеля, каталог номеров, заявки на бронирование и их обработка.",
    version="1.0.0",
)

app.include_router(hotel.router)
app.include_router(rooms.router)
app.include_router(bookings.router)
app.include_router(auth.router)
app.include_router(account.router)
app.include_router(admin.router)
app.include_router(admin_crm.router)
app.include_router(admin_rooms.router)
app.include_router(services.router)
app.include_router(admin_services.router)


@app.get("/api/health", tags=["health"])
def health() -> dict[str, str]:
    return {"status": "ok"}
`, {
      3: 'Импорт FastAPI даёт класс приложения и механизм маршрутизации.',
      10: 'Переменная app — та самая цель команды uvicorn app.main:app.',
      16: 'include_router добавляет целую группу маршрутов из отдельного модуля.',
      28: 'Декоратор связывает GET и /api/health с функцией.',
      30: 'Словарь Python автоматически сериализуется в JSON.',
    }, [
      '`main.py` собирает композицию, но не содержит бизнес-правил.',
      'Порядок роутеров важен при совпадающих шаблонах; статические маршруты внутри модулей объявлены осмысленно.',
      'Текст title и description попадает в Swagger автоматически.',
    ], [
      'Файл main — это сборочный узел.',
      'Каждая предметная группа живёт в собственном роутере. Main только подключает их к приложению.',
      'Декоратор эпп точка гет можно прочитать буквально: когда придёт GET на этот путь, вызови следующую функцию.',
    ]),
    slide('APIRouter: префикс и теги вместо повторения', [
      '`APIRouter(prefix="/api/rooms", tags=["rooms"])` задаёт общий префикс и группу Swagger.',
      '`@router.get("")` в итоге означает `GET /api/rooms`.',
      '`@router.get("/{slug}")` добавляет параметр пути.',
      'Такой модуль можно перенести или подключить к другому приложению целиком.',
    ], [
      'Роутер похож на маленькое FastAPI-приложение.',
      'Префикс пишется один раз, поэтому все обработчики номеров начинаются с api rooms.',
      'Фигурные скобки в пути обозначают переменную. Например, слово люкс попадёт в аргумент slug.',
    ], { visual: 'layers' }),
    codeSlide('Чтение каталога: параметры, зависимости, SQL', 'backend/app/routers/rooms.py', 16, String.raw`
router = APIRouter(prefix="/api/rooms", tags=["rooms"])


@router.get("", response_model=list[RoomOut])
def list_rooms(
    capacity: int | None = Query(default=None, ge=1, description="Минимальная вместимость"),
    max_price: int | None = Query(default=None, ge=0, description="Максимальная цена за ночь"),
    db: Session = Depends(get_db),
) -> list[Room]:
    query = select(Room).order_by(Room.price_per_night)
    if capacity is not None:
        query = query.where(Room.capacity >= capacity)
    if max_price is not None:
        query = query.where(Room.price_per_night <= max_price)
    return list(db.scalars(query))
`, {
      19: 'response_model описывает массив объектов RoomOut и формирует схему OpenAPI.',
      21: 'Query(ge=1) отклоняет capacity=0 и отрицательные значения с ошибкой 422.',
      23: 'Depends(get_db) вызывает зависимость и передаёт функции готовую Session.',
      25: 'select(Room) — построитель SQL, ещё не выполненный запрос.',
      26: 'Условия добавляются только при наличии параметра; фильтрация происходит в PostgreSQL.',
      30: 'scalars выполняет запрос и возвращает первую колонку — объекты Room.',
    }, [
      '`capacity` и `max_price` приходят из query string: `?capacity=4&max_price=13000`.',
      'FastAPI сам преобразует текст параметра в `int` по аннотации.',
      'Порядок `price_per_night` делает выдачу предсказуемой: от дешёвых к дорогим.',
    ], [
      'Это полный публичный endpoint каталога.',
      'Аннотации типов здесь рабочая часть механизма: по ним FastAPI понимает, как преобразовать и проверить параметры.',
      'SQLAlchemy собирает запрос постепенно. Если фильтров нет, выполняется простой select с сортировкой; если есть, добавляются where.',
    ]),
    codeSlide('Зависимость `get_db`: ресурс с гарантированным закрытием', 'backend/app/database.py', 7, String.raw`
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg://kivana:kivana@localhost:5432/kivana",
)

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False)


class Base(DeclarativeBase):
    pass


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
`, {
      12: 'Engine управляет пулом соединений; pool_pre_ping проверяет соединение перед выдачей.',
      13: 'SessionLocal — фабрика ORM-сессий; autoflush=False делает запись более явной.',
      16: 'Base — общий родитель всех декларативных моделей.',
      20: 'yield передаёт Session обработчику; после него FastAPI продолжает выполнение finally.',
      24: 'close возвращает соединение в пул даже при исключении.',
    }, [
      'Зависимость — функция, которую FastAPI вызывает ради аргумента обработчика.',
      'Генератор с `yield` позволяет добавить очистку после завершения запроса.',
      'Это убирает повторяющийся код открытия и закрытия соединений из всех роутеров.',
    ], 'Depends часто сравнивают с автоматическим внедрением ресурса. Ты объявляешь, что функции нужна Session, а FastAPI получает её через get db и гарантированно закрывает после запроса.'),
    codeSlide('Параметр пути и ошибка 404', 'backend/app/routers/rooms.py', 33, String.raw`
def room_by_slug(db: Session, slug: str) -> Room:
    room = db.scalar(select(Room).where(Room.slug == slug))
    if room is None:
        raise HTTPException(status_code=404, detail="Номер не найден")
    return room


@router.get("/{slug}", response_model=RoomOut)
def get_room(slug: str, db: Session = Depends(get_db)) -> Room:
    return room_by_slug(db, slug)
`, {
      34: 'Выражение с == здесь не сравнение Python, а SQL-условие SQLAlchemy.',
      36: 'HTTPException превращается FastAPI в JSON {"detail": …} с нужным статусом.',
      40: 'slug в шаблоне пути и в сигнатуре совпадают — так FastAPI связывает значение.',
    }, [
      'Если записи нет, `scalar` возвращает `None`, а код намеренно отвечает 404.',
      'Общий `room_by_slug` используется и карточкой, и котировкой: правило не дублируется.',
      'Возвращаемый `Room` затем проходит фильтр `RoomOut`.',
    ], 'Карточка номера использует человекочитаемый slug. Отсутствие записи — нормальная HTTP-ситуация четыреста четыре, а не неожиданный сбой сервера.'),
    codeSlide('Pydantic: общая схема дат и гостей', 'backend/app/schemas.py', 101, String.raw`
class StayIn(BaseModel):
    check_in: date
    check_out: date
    guests: int = Field(ge=1, le=20)
    promo_code: str | None = Field(default=None, max_length=32)

    @field_validator("promo_code")
    @classmethod
    def empty_promo_to_none(cls, value: str | None) -> str | None:
        return (value or "").strip() or None

    @model_validator(mode="after")
    def check_dates(self) -> "StayIn":
        today = hotel_time.hotel_today()
        if self.check_in < today:
            raise ValueError("Дата заезда не может быть в прошлом")
        if (self.check_in - today).days > MAX_LEAD_DAYS:
            raise ValueError(f"Заезд можно запланировать не дальше чем на {MAX_LEAD_DAYS} дней вперёд")
        if self.check_out <= self.check_in:
            raise ValueError("Дата выезда должна быть позже даты заезда")
        if (self.check_out - self.check_in).days > MAX_STAY_NIGHTS:
            raise ValueError(f"Максимальная длительность проживания — {MAX_STAY_NIGHTS} ночей")
        return self
`, {
      101: 'BaseModel объявляет проверяемую структуру данных.',
      104: 'Field(ge=1, le=20) задаёт границы без ручных if.',
      110: 'Валидатор поля превращает пустой промокод в None.',
      115: 'Валидатор модели нужен, потому что правила связывают check_in и check_out.',
      117: 'Сегодня берётся по часовому поясу отеля, а не по UTC-серверу.',
    }, [
      'Ошибка `ValueError` внутри валидатора становится ответом 422 с указанием поля.',
      'Тип `date` принимает ISO-строку `YYYY-MM-DD` и создаёт объект даты Python.',
      'Схема используется и котировкой, и созданием брони — правила не расходятся.',
    ], [
      'Pydantic снимает с роутера механические проверки.',
      'Одно поле удобно проверять field validator. Связь двух дат — model validator после заполнения модели.',
      'Причём котировка и создание используют одну схему Stay In. Нельзя получить цену на допустимые даты, а затем отправить бронь с другими правилами.',
    ]),
    codeSlide('Наследование схем: бронь расширяет условия проживания', 'backend/app/schemas.py', 129, String.raw`
class BookingCreate(StayIn):
    model_config = ConfigDict(str_strip_whitespace=True)

    room_id: int
    guest_name: str = Field(min_length=2, max_length=120)
    phone: str = Field(max_length=40)
    comment: str | None = Field(default=None, max_length=1000)

    @field_validator("phone")
    @classmethod
    def check_phone(cls, value: str) -> str:
        return validate_phone(value)

    @field_validator("comment")
    @classmethod
    def empty_comment_to_none(cls, value: str | None) -> str | None:
        return value or None
`, {
      129: 'BookingCreate наследует check_in, check_out, guests и promo_code из StayIn.',
      130: 'Строки автоматически обрезаются по краям; пароли в других схемах специально не обрезаются.',
      137: 'Телефон проверяется по количеству цифр, а не по конкретному оформлению.',
      144: 'Комментарий из одних пробелов становится None и не вызывает ручной разбор.',
    }, [
      'Наследование здесь означает повторное использование контракта.',
      'Pydantic проверяет то, что видно в запросе. Вместимость конкретного номера требует базы и проверяется позже.',
      'Это разграничение помогает понять, почему ошибки бывают 422, 400 и 409.',
    ], 'Booking Create добавляет к датам и гостям идентификатор номера, имя, телефон и комментарий. Наследование избавляет от копирования валидаторов.'),
    slide('Карта ошибок: почему статусы различаются', [
      '`400` — данные формально прочитаны, но нарушено бизнес-правило: номер снят с продажи.',
      '`401` — нет действующего входа; `403` — вход есть, но права или подтверждение не подходят.',
      '`404` — ресурс не найден; владельцу чужая бронь тоже выглядит как 404.',
      '`409` — конфликт текущего состояния: занятые даты или недопустимый переход.',
      '`422` — Pydantic или параметры не прошли проверку формы; `429` — превышена частота.',
    ], [
      'HTTP-статус — это машиночитаемый смысл ответа.',
      'Он позволяет фронтенду отличить неверный ввод от истёкшей сессии или конфликта бронирования.',
      'Текст detail при этом остаётся понятным человеку. Утилита api Error Message выводит его в форме.',
    ], { visual: 'layers' }),
    shotSlide('Как выглядит ответ API', '28-api-json', [
      'Это реальный `GET /api/rooms?capacity=4&max_price=13000`.',
      'Фильтры оставляют только подходящие номера; каждый объект соответствует `RoomOut`.',
      'Массив JSON легко превращается в `Room[]` на стороне TypeScript.',
      'Браузер показывает сырой JSON, а Nuxt использует те же данные для красивых карточек.',
    ], [
      'На скриншоте — результат API без Nuxt-страницы.',
      'Обрати внимание на поля: slug, описание, цена, вместимость, площадь, удобства, изображение и доступность.',
      'Это контракт между backend и frontend. Если меняется название поля, нужно менять и TypeScript-интерфейс, и шаблон.',
    ]),
    slide('Архитектурное правило: кто владеет транзакцией', [
      'Роутер получает HTTP-запрос, вызывает доменные функции и в конце делает `db.commit()`.',
      'Доменные функции меняют объекты и делают `flush`, но не фиксируют транзакцию сами.',
      'Поэтому статус, событие, уборки и связанные заказы сохраняются атомарно.',
      'Письма ставятся в `BackgroundTasks` и отправляются после успешного ответа.',
    ], [
      'В проекте есть важное соглашение: коммит выполняет роутер, а не доменная функция.',
      'Благодаря этому несколько действий можно объединить в одну транзакцию. При ошибке откатится всё, а не половина.',
      'Фоновые письма тоже не уйдут для неудачного запроса. Это защищает от письма о брони, которой в базе нет.',
    ], { visual: 'layers', point: 'Функция change_status не коммитит — это осознанное архитектурное решение.' }),
    quizSlide('Проверка: FastAPI и Pydantic', [
      { q: 'Что делает Depends(get_db)?', o: ['Создаёт HTML', 'Передаёт Session и закрывает её после запроса', 'Проверяет пароль'], a: 1, w: 'get_db — генератор с yield и finally close.' },
      { q: 'Когда Pydantic отвечает 422?', o: ['При неверных типах или правилах входной схемы', 'При конфликте дат', 'При истёкшей сессии'], a: 0, w: 'Конфликт дат — 409, отсутствие входа — 401.' },
      { q: 'Зачем response_model=RoomOut?', o: ['Для CSS', 'Для контроля формы ответа и OpenAPI', 'Для запуска Docker'], a: 1, w: 'Схема описывает сериализацию и документацию.' },
      { q: 'Где выполняется фильтрация номеров?', o: ['В PostgreSQL через WHERE', 'Только в CSS', 'В браузере после скачивания всей базы'], a: 0, w: 'SQLAlchemy добавляет условия в SQL-запрос.' },
      { q: 'Почему доменная функция не делает commit?', o: ['Python так запрещает', 'Чтобы роутер объединял изменения в одну транзакцию', 'Чтобы данные никогда не сохранялись'], a: 1, w: 'Роутер владеет границей транзакции.' },
    ]),
  ],
})
