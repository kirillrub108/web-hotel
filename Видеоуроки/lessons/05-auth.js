lesson({
  id: 'auth',
  short: '05 Доступ',
  title: '05 · Регистрация, пароли, cookie-сессии, роли и безопасность',
  slides: [
    heroSlide('Аккаунты и доступ', 'Как Kivana хэширует пароли, подтверждает email, хранит сессии в БД, различает роли и ограничивает частоту запросов.', ['Argon2id', 'zxcvbn', 'httpOnly cookie', 'SHA-256', 'RBAC'], 'Пятый урок — аккаунты и безопасность. Мы проследим регистрацию, вход, подтверждение почты, сброс пароля и проверку роли администратора.'),
    slide('Три разные задачи: идентификация, вход, авторизация', [
      'Идентификация: какой это пользователь — запись `users` с уникальным email.',
      'Аутентификация: доказал ли он владение паролем и есть ли живая сессия.',
      'Авторизация: что ему разрешено — бронирование после email, админка после проверки роли.',
      'Подтверждение почты — отдельный факт `email_verified_at`, а не признак правильного пароля.',
    ], [
      'Сначала разделим понятия.',
      'Email говорит, к какой записи относится попытка входа. Пароль и сессия доказывают вход. Роль и подтверждение почты решают, какие действия доступны.',
      'В проекте это разные проверки: require user, require verified user и require admin.',
    ], { visual: 'auth' }),
    codeSlide('Пароль: длина, словарь и понятная причина отказа', 'backend/app/passwords.py', 15, String.raw`
PASSWORD_MIN_LENGTH = int(os.getenv("PASSWORD_MIN_LENGTH", "15"))
PASSWORD_MAX_LENGTH = 128
MIN_ZXCVBN_SCORE = 3
SITE_WORDS = ["kivana"]

hasher = PasswordHasher()


def check_password(password: str, *, email: str, full_name: str) -> str | None:
    password = normalize_password(password)
    if len(password) < PASSWORD_MIN_LENGTH:
        return f"Пароль должен быть не короче {PASSWORD_MIN_LENGTH} символов"
    if len(password) > PASSWORD_MAX_LENGTH:
        return f"Пароль должен быть не длиннее {PASSWORD_MAX_LENGTH} символов"

    words = [email, email.partition("@")[0], full_name, *SITE_WORDS]
    user_inputs = [word for word in words if len(word) >= 3]
    result = zxcvbn(password, user_inputs=user_inputs, max_length=PASSWORD_MAX_LENGTH)
    if result["score"] >= MIN_ZXCVBN_SCORE:
        return None

    dictionaries = _dictionaries(result["sequence"])
    if "user_inputs" in dictionaries:
        return "Похож на ваш email или имя"
    if "passwords" in dictionaries:
        return "Слишком распространённый пароль"
    return "Слишком предсказуемый — добавьте ещё одно слово"
`, {
      15: 'Минимальная длина приходит из окружения и синхронизируется с подсказкой Nuxt.',
      21: 'Один PasswordHasher используется для создания и проверки Argon2id-хэшей.',
      24: 'Сначала NFC-нормализация и длина, затем оценка предсказуемости.',
      34: 'zxcvbn получает персональные слова: email, имя и название сайта.',
      36: 'Score 3 или 4 пропускает пароль; меньше — формируется конкретная причина.',
    }, [
      'NIST рекомендует длинные пароли и проверку по словарям, а не обязательные правила состава.',
      'Фраза из нескольких несвязанных слов длинная и запоминаемая. Слово Kivana или имя пользователя делают пароль слабее.',
      'Функция возвращает None при успехе или русский текст проблемы, который появится под полем.',
    ], 'Политика паролей построена вокруг длины и реальной предсказуемости. Нет правила «обязательно заглавная и спецсимвол», зато слабые шаблоны и персональные слова отсекаются.'),
    slide('Argon2id и NFC: что именно попадает в базу', [
      '`hash_password` нормализует строку и вызывает `PasswordHasher.hash`.',
      'Хэш содержит алгоритм, параметры и случайную соль; открытый пароль не сохраняется.',
      'При входе `verify` вычисляет сравнение; неверный хэш или пароль возвращает `False`.',
      'NFC делает одинаковые Unicode-написания одним паролем; пробелы специально не обрезаются.',
      'При устаревании параметров `needs_rehash` обновляет хэш во время успешного входа.',
    ], [
      'Пароль нельзя зашифровать обратимо: база хранит только медленный хэш Argon2id.',
      'Случайная соль делает одинаковые пароли разными записями, а вычислительная стоимость замедляет перебор.',
      'NFC-нормализация решает тонкую проблему Unicode: одна и та же буква может быть представлена разной последовательностью кодовых точек.',
    ], { visual: 'auth' }),
    codeSlide('Регистрация: одинаковый ответ для занятого адреса', 'backend/app/routers/auth.py', 99, String.raw`
@router.post(
    "/register",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(limiter) for limiter in account_limiters],
)
def register(payload: RegisterIn, background: BackgroundTasks, db: Session = Depends(get_db)) -> None:
    # Пароль проверяется и хэшируется до поиска email: ответ и время ответа не зависят от того, занят ли адрес.
    ensure_strong_password(payload.password, "password", payload.email, payload.full_name)
    password_hash = hash_password(payload.password)

    existing = db.scalar(select(User).where(User.email == payload.email))
    if existing is not None:
        if existing.is_active:
            background.add_task(send_mail, account_exists_mail(existing.email, existing.full_name))
        return

    user = User(
        email=payload.email,
        password_hash=password_hash,
        full_name=payload.full_name,
        consent_at=datetime.now(UTC),
    )
    db.add(user)
    try:
        db.flush()
    except IntegrityError:
        db.rollback()
        return
    token = issue_email_token(db, user, TokenPurpose.VERIFY_EMAIL)
    db.commit()
    background.add_task(send_mail, verify_email_mail(user.email, user.full_name, token))
`, {
      101: '204 означает успех без тела ответа.',
      102: 'Общий лимитер выполняется до обработчика.',
      106: 'Дорогое хэширование выполняется до поиска email, выравнивая время ответа.',
      110: 'Занятый адрес не выдаётся наружу: владельцу уходит письмо, посетителю тот же 204.',
      123: 'Уникальный индекс ловит параллельную регистрацию того же email.',
      128: 'Токен создаётся до commit; письмо выполняется фоном после успешного ответа.',
    }, [
      'Регистрация не отвечает «этот email уже существует» — иначе любой мог бы проверять чужие адреса.',
      'Согласие на обработку данных фиксируется моментом `consent_at`.',
      'Гонка двух регистраций разрешается уникальным индексом, а не только предварительным SELECT.',
    ], 'В регистрации важна защита от перечисления аккаунтов. Новый и занятый адрес получают одинаковый статус, а дорогие операции выполняются в одинаковом порядке.'),
    codeSlide('Вход: фиктивный хэш и создание сессии', 'backend/app/routers/auth.py', 133, String.raw`
@router.post("/login", response_model=UserOut, dependencies=[Depends(limiter) for limiter in login_limiters])
def login(payload: LoginIn, response: Response, db: Session = Depends(get_db)) -> User:
    user = db.scalar(select(User).where(User.email == payload.email))
    password_ok = verify_password(user.password_hash if user else DUMMY_PASSWORD_HASH, payload.password)
    if user is None or not password_ok or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=LOGIN_FAILED)

    if needs_rehash(user.password_hash):
        user.password_hash = hash_password(payload.password)
    user.last_login_at = datetime.now(UTC)
    start_session(db, user, response)
    db.commit()
    return user
`, {
      136: 'Для несуществующего email тоже проверяется Argon2 — против заранее созданного DUMMY_PASSWORD_HASH.',
      137: 'Одна ошибка «Неверный email или пароль» не раскрывает, какая часть неверна.',
      141: 'При необходимости хэш обновляется, пока известен открытый пароль.',
      144: 'start_session добавляет строку и инструкцию Set-Cookie в ответ.',
    }, [
      'Проверка фиктивного хэша выравнивает время ответа для существующего и несуществующего адреса.',
      'После успеха возвращается `UserOut`: без password_hash и служебных полей.',
      'Cookie отправится браузеру через Nuxt proxy вместе с ответом.',
    ], 'При входе система одинаково отвечает на любые неверные учётные данные. Успех создаёт новую независимую сессию и обновляет время последнего входа.'),
    codeSlide('Сессия: токен в cookie, только хэш в базе', 'backend/app/sessions.py', 26, String.raw`
def start_session(db: Session, user: User, response: Response) -> None:
    now = datetime.now(UTC)
    db.execute(delete(UserSession).where(UserSession.user_id == user.id, UserSession.expires_at <= now))
    token, token_hash = new_token()
    ttl = session_ttl(user)
    db.add(UserSession(user_id=user.id, token_hash=token_hash, expires_at=now + ttl))
    response.set_cookie(
        SESSION_COOKIE,
        token,
        max_age=int(ttl.total_seconds()),
        httponly=True,
        samesite="lax",
        secure=COOKIE_SECURE,
    )
`, {
      30: 'Истёкшие сессии пользователя очищаются при следующем входе без планировщика.',
      30: 'new_token возвращает случайные 256 бит и их SHA-256.',
      31: 'Гость получает 14 дней, администратор — 12 часов.',
      32: 'В таблицу уходит token_hash; исходный токен там не появляется.',
      37: 'httpOnly не даёт JavaScript прочитать cookie; SameSite=Lax ограничивает межсайтовые действия.',
      39: 'Secure включается при HTTPS через COOKIE_SECURE=true.',
    }, [
      'Серверная сессия позволяет отозвать вход удалением строки.',
      'Даже утечка таблицы sessions не выдаёт готовые токены: по SHA-256 восстановить исходное значение нельзя.',
      'Выход удаляет только текущую сессию. Смена пароля оставляет текущую и завершает остальные; сброс завершает все.',
    ], 'Это альтернатива JWT с конкретным преимуществом: состояние можно мгновенно отозвать. Цена решения — обращение к базе при проверке текущего пользователя.'),
    codeSlide('Граница прав: три зависимости FastAPI', 'backend/app/sessions.py', 60, String.raw`
def get_current_user(request: Request, db: Session = Depends(get_db)) -> User | None:
    token = request.cookies.get(SESSION_COOKIE)
    if not token:
        return None
    return db.scalar(
        select(User)
        .join(UserSession, UserSession.user_id == User.id)
        .where(
            UserSession.token_hash == hash_token(token),
            UserSession.expires_at > datetime.now(UTC),
            User.is_active,
        )
    )


def require_user(user: User | None = Depends(get_current_user)) -> User:
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Требуется вход")
    return user


def require_verified_user(user: User = Depends(require_user)) -> User:
    if user.email_verified_at is None:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Подтвердите email, чтобы бронировать номера")
    return user


def require_admin(user: User = Depends(require_user)) -> User:
    if user.role != UserRole.ADMIN:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Доступ только для администратора")
    return user
`, {
      61: 'Без cookie возвращается None: это нормально для публичных страниц и котировки.',
      68: 'Поиск идёт по хэшу, сроку действия и активности пользователя.',
      75: 'require_user превращает отсутствие входа в 401.',
      81: 'Подтверждение email обязательно именно для создания брони.',
      87: 'Все /api/admin/* подключают require_admin на уровне APIRouter.',
    }, [
      'Права проверяются на backend у каждого защищённого запроса.',
      'Пользовательский интерфейс может скрыть ссылку, но это удобство. Настоящая граница — зависимость в API.',
      'Блокировка активности `is_active=false` отсекает даже ранее выданную сессию.',
    ], 'Здесь собрана вся лестница доступа: текущий пользователь, обязательный вход, подтверждённая почта и роль администратора.'),
    slide('Email-токены: одноразовые, ограниченные по времени', [
      'Новый токен гасит прежние неиспользованные токены той же цели через `used_at`.',
      'Подтверждение живёт 24 часа, сброс пароля — 1 час.',
      '`take_email_token` читает строку `FOR UPDATE`: двойной клик обрабатывается последовательно.',
      'Проверяются назначение, активный пользователь, отсутствие `used_at` и срок `expires_at`.',
      'Отправка писем ограничена ещё и по аккаунту: не чаще минуты и не больше пяти в час.',
    ], [
      'Ссылки из писем используют похожий принцип хэширования, но это не сессия.',
      'У токена есть назначение: подтверждение нельзя подставить в сброс пароля.',
      'Блокировка FOR UPDATE делает повторное использование предсказуемым: второй запрос увидит уже погашенную ссылку.',
    ], { visual: 'auth' }),
    slide('Почему ссылка подтверждается кнопкой POST', [
      'Почтовые сервисы и антивирусы могут автоматически открывать ссылки для проверки.',
      'Если GET сразу подтверждал бы email или менял пароль, действие выполнилось бы без человека.',
      '`verify-email.vue` только читает `?token=` и показывает кнопку.',
      'Нажатие отправляет `POST /api/auth/verify-email`; лишь оно меняет состояние.',
    ], [
      'GET предназначен для чтения и может безопасно предзагружаться. Изменение состояния через него здесь было бы ошибкой.',
      'Поэтому открытие письма лишь показывает страницу. Пользователь явно нажимает подтверждение, и Vue отправляет POST.',
      'При успехе обновляется состояние текущего пользователя, чтобы кабинет сразу увидел подтверждённую почту.',
    ], { visual: 'request' }),
    codeSlide('Frontend: удобный редирект перед защищённой страницей', 'frontend/app/middleware/auth.global.ts', 7, String.raw`
export default defineNuxtRouteMiddleware(async (to) => {
  const isAdminArea = inSection(to.path, '/admin')
  if (!isAdminArea && !inSection(to.path, '/account')) {
    return
  }

  const { user, load } = useCurrentUser()
  await load()
  if (!user.value) {
    return navigateTo({ path: '/login', query: { next: to.fullPath } })
  }
  if (isAdminArea && user.value.role !== 'admin') {
    return navigateTo('/account')
  }
})
`, {
      7: 'Глобальный middleware выполняется на каждой навигации, включая SSR.',
      9: 'Публичные страницы пропускаются без запроса аккаунта.',
      14: 'callOnce внутри load ограничивает /api/auth/me одной загрузкой.',
      16: 'next сохраняет исходный адрес, чтобы после входа вернуть пользователя.',
      18: 'Обычного гостя из /admin перенаправляют в кабинет.',
    }, [
      'Middleware улучшает интерфейс: не даёт отрисовать пустую админку и мигающие данные.',
      'Но обойти его можно прямым HTTP-запросом, поэтому backend всё равно проверяет роль.',
      'Страница login дополнительно принимает только локальный `next`, начинающийся с одной косой черты.',
    ], 'Nuxt middleware отвечает за навигацию, а не за окончательную безопасность. Настоящие данные защищает API.'),
    codeSlide('Rate limiting: два счётчика у чувствительных действий', 'backend/app/security.py', 19, String.raw`
class RateLimiter:
    def __init__(self, limit: int, window_seconds: int, per_client: bool = True) -> None:
        self.limit = limit
        self.window_seconds = window_seconds
        self.per_client = per_client
        self.hits: dict[str, list[float]] = defaultdict(list)

    def __call__(self, request: Request) -> None:
        now = time.monotonic()
        if not self.per_client:
            key = "*"
        else:
            key = request.client.host if request.client else "unknown"
        recent = [hit for hit in self.hits[key] if now - hit < self.window_seconds]
        if len(recent) >= self.limit:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Слишком много запросов. Попробуйте через несколько минут",
            )
        recent.append(now)
        self.hits[key] = recent
`, {
      34: 'Счётчик хранит моменты запросов по ключу в памяти процесса.',
      39: 'per_client=False даёт общий ключ * и общий потолок на сайт.',
      42: 'Старые события выпадают из скользящего окна.',
      43: 'Превышение немедленно возвращает 429.',
    }, [
      'Создание брони: 5 запросов с IP и 30 на весь сайт за 10 минут.',
      'Вход и аккаунтные письма: 10 с IP и 30 на сайт за то же окно.',
      'Счётчики обнуляются при перезапуске; для нескольких Uvicorn-процессов нужно общее хранилище, например Redis.',
    ], 'Ограничитель использует скользящее окно. В проекте есть лимит по IP и независимый общий потолок, потому что заголовок с IP в dev-режиме может быть подделан.'),
    slide('Письма и восстановление пароля', [
      'Без `RESEND_API_KEY` `MAIL_BACKEND=console` печатает письмо и ссылку в лог backend.',
      'С `resend` backend отправляет HTTPS-запрос во внешний API; ошибка логируется и не откатывает действие.',
      '`forgot-password` всегда отвечает 204, не раскрывая наличие аккаунта.',
      'Слабый новый пароль не гасит reset-токен: его можно исправить по той же ссылке.',
      'Успешный сброс подтверждает email и удаляет все сессии пользователя.',
    ], [
      'В разработке не нужен реальный почтовый ящик. Ссылку можно взять из docker compose logs backend.',
      'Восстановление снова не раскрывает аккаунт и дополнительно ограничивает письма по адресу.',
      'После успешного сброса все старые входы завершаются: если пароль был скомпрометирован, прежние сессии больше не помогут.',
    ], { term: ['$|docker compose logs -f backend', 'INFO: app.mail: To: user@example.com', 'Subject: Подтвердите email — Kivana', 'http://localhost:3000/verify-email?token=…', '', '# письмо в console-режиме; открыть ссылку и нажать кнопку'] }),
    quizSlide('Проверка: аккаунты и безопасность', [
      { q: 'Что хранится в таблице sessions?', o: ['Открытый пароль', 'Исходный cookie-токен', 'SHA-256 токена и срок действия'], a: 2, w: 'Исходный токен существует только в cookie и при проверке хэшируется.' },
      { q: 'Чем 401 отличается от 403?', o: ['401 — нет входа, 403 — вход есть, но прав недостаточно', 'Это одно и то же', '403 — нет базы'], a: 0, w: 'Подтверждение email и роль проверяются после входа.' },
      { q: 'Почему email подтверждается POST по кнопке?', o: ['POST быстрее', 'GET могут автоматически открыть почтовые сканеры', 'Так требует CSS'], a: 1, w: 'Изменение состояния должно быть явным действием человека.' },
      { q: 'Зачем DUMMY_PASSWORD_HASH?', o: ['Для входа без пароля', 'Чтобы одинаково долго отвечать на неизвестный email', 'Для хранения токена'], a: 1, w: 'Argon2 выполняется и при несуществующем пользователе.' },
      { q: 'Достаточно ли middleware для защиты админки?', o: ['Да', 'Нет, require_admin обязателен на API', 'Только на телефоне'], a: 1, w: 'Middleware управляет страницей; backend защищает данные и действия.' },
    ]),
    slide('Практика: полный цикл аккаунта', [
      'Зарегистрируй новый тестовый адрес и получи ссылку из `docker compose logs backend`.',
      'До подтверждения войди и убедись, что кабинет открыт, а форма брони просит подтвердить email.',
      'Открой ссылку, нажми POST-кнопку и проверь доступ к бронированию.',
      'Открой `/admin` под гостем, затем войди администратором и сравни результат.',
    ], 'Закрепи урок на новом аккаунте. Обрати внимание на разницу: войти можно и без подтверждения, а бронировать нельзя. Затем сравни редиректы гостя и администратора.', { visual: 'auth', checklist: ['Ссылка найдена в логе', 'Ограничение до email проверено', 'Подтверждение выполнено кнопкой', 'Доступ гостя и администратора сравнен'] }),
  ],
})
