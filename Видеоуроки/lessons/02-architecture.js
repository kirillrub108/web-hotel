lesson({
  id: 'architecture',
  short: '02 Архитектура',
  title: '02 · Docker, запросы, SSR и связь frontend с backend',
  slides: [
    heroSlide('Как части проекта работают вместе', 'Разберём HTTP, API, SSR, контейнеры, внутреннюю сеть Docker и proxy /api/** — на реальных конфигах Kivana.', ['HTTP', 'Docker Compose', 'Nitro proxy', 'SSR', 'cookie'], 'Второй урок — архитектура. После него ты сможешь рассказать, что происходит с момента открытия адреса до появления данных на экране.'),
    slide('Минимальная теория: клиент, сервер, HTTP и JSON', [
      'Браузер — клиент: отправляет HTTP-запрос с методом, путём, заголовками и иногда телом.',
      'FastAPI — HTTP-сервер: выбирает обработчик по методу и пути, возвращает статус и JSON.',
      '`GET` читает данные, `POST` создаёт или выполняет действие, `PATCH` меняет, `DELETE` удаляет.',
      'JSON — текстовый формат объектов и массивов, понятный и JavaScript, и Python.',
    ], [
      'Начнём с HTTP. Когда ты открываешь каталог, браузер или сервер Nuxt отправляет GET-запрос на путь api rooms.',
      'FastAPI находит подходящий маршрут и возвращает JSON со статусом двести. Если входные параметры неверны, вернёт четыреста двадцать два; при конфликте дат — четыреста девять.',
      'JSON — это посредник между мирами: Python превращает в него объекты, а TypeScript читает их как типизированные данные.',
    ], { visual: 'request', point: 'Frontend не читает PostgreSQL напрямую. Он общается только с HTTP API.' }),
    slide('Зачем здесь три контейнера', [
      '`db` — PostgreSQL 16: отдельный процесс и постоянный том для данных.',
      '`backend` — Python, FastAPI и Uvicorn: бизнес-правила и API.',
      '`frontend` — Node.js и Nuxt: SSR-страницы, клиентский JavaScript и proxy.',
      'Compose создаёт внутреннюю сеть: сервисы находят друг друга по именам `db` и `backend`.',
    ], [
      'Docker упаковывает каждую среду в контейнер. Поэтому версии Python, Node и PostgreSQL одинаковы у всех, кто запускает проект.',
      'Контейнер — это изолированный процесс, а не обязательно виртуальная машина. Compose описывает сразу три таких процесса и их сеть.',
      'Внутри этой сети адрес backend двоеточие восемь тысяч разрешается по имени контейнера. С хоста мы используем локалхост и опубликованные порты.',
    ], { visual: 'stack' }),
    codeSlide('Compose: база и постоянное хранилище', 'docker-compose.yml', 1, String.raw`
name: kivana

services:
  db:
    image: postgres:16-alpine
    environment:
      POSTGRES_USER: \${POSTGRES_USER:-kivana}
      POSTGRES_PASSWORD: \${POSTGRES_PASSWORD:-kivana}
      POSTGRES_DB: \${POSTGRES_DB:-kivana}
    ports:
      - "127.0.0.1:5432:5432"
    volumes:
      - db-data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -h 127.0.0.1 -U \${POSTGRES_USER:-kivana} -d \${POSTGRES_DB:-kivana}"]
      interval: 5s
      timeout: 5s
      retries: 12
`, {
      5: 'Готовый образ PostgreSQL: компилировать базу не нужно.',
      7: 'Синтаксис \${ИМЯ:-значение} берёт переменную окружения или подставляет значение по умолчанию.',
      12: 'Порт привязан к 127.0.0.1: к базе можно подключиться с этого компьютера, но не из внешней сети.',
      14: 'Именованный том хранит данные отдельно от жизненного цикла контейнера.',
      17: 'Healthcheck по TCP отличает готовность принимать подключения от ранней инициализации.',
    }, [
      'YAML описывает желаемое состояние: образы, порты, переменные, тома и зависимости.',
      'Первая часть `5432` — порт хоста, вторая — порт внутри контейнера.',
      'Том `db-data` сохраняет таблицы при обычном `docker compose down`.',
    ], [
      'Прочитаем конфигурацию базы. Образ postgres шестнадцать alpine задаёт версию и компактную операционную основу.',
      'Переменные создают пользователя и базу при первом запуске пустого тома.',
      'Привязка к сто двадцать семь точка ноль точка ноль точка один означает только локальное подключение.',
      'Healthcheck важен: backend должен стартовать после реальной готовности базы, а не просто после запуска процесса.',
    ]),
    codeSlide('Compose: правильный порядок запуска backend', 'docker-compose.yml', 22, String.raw`
  backend:
    build: ./backend
    environment:
      DATABASE_URL: postgresql+psycopg://\${POSTGRES_USER:-kivana}:\${POSTGRES_PASSWORD:-kivana}@db:5432/\${POSTGRES_DB:-kivana}
      APP_BASE_URL: \${APP_BASE_URL:-http://localhost:3000}
      MAIL_BACKEND: \${MAIL_BACKEND:-}
      RESEND_API_KEY: \${RESEND_API_KEY:-}
      MAIL_FROM: \${MAIL_FROM:-Kivana <no-reply@kivana.ru>}
      ADMIN_EMAIL: \${ADMIN_EMAIL:-admin@kivana.ru}
      ADMIN_PASSWORD: \${ADMIN_PASSWORD:-tidy copper lantern orbit}
      SEED_DEMO: \${SEED_DEMO:-true}
      DEMO_PASSWORD: \${DEMO_PASSWORD:-silver harbor morning tea}
      PASSWORD_MIN_LENGTH: \${PASSWORD_MIN_LENGTH:-15}
      SESSION_TTL_GUEST_DAYS: \${SESSION_TTL_GUEST_DAYS:-14}
      SESSION_TTL_ADMIN_HOURS: \${SESSION_TTL_ADMIN_HOURS:-12}
      COOKIE_SECURE: \${COOKIE_SECURE:-false}
      HOTEL_TZ: \${HOTEL_TZ:-Europe/Moscow}
      FREE_CANCEL_HOURS: \${FREE_CANCEL_HOURS:-48}
      AUTO_CONFIRM_MAX_NIGHTS: \${AUTO_CONFIRM_MAX_NIGHTS:-7}
      AUTO_CONFIRM_MAX_TOTAL: \${AUTO_CONFIRM_MAX_TOTAL:-60000}
      AUTO_CONFIRM_MAX_LEAD_DAYS: \${AUTO_CONFIRM_MAX_LEAD_DAYS:-180}
      MAX_STAY_NIGHTS: \${MAX_STAY_NIGHTS:-30}
      MAX_LEAD_DAYS: \${MAX_LEAD_DAYS:-365}
      MAX_PENDING_PER_CLIENT: \${MAX_PENDING_PER_CLIENT:-3}
      ROOM_SERVICE_HOURS: \${ROOM_SERVICE_HOURS:-08:00-23:00}
      ADMIN_NOTIFY_EMAIL: \${ADMIN_NOTIFY_EMAIL:-}
      FORWARDED_ALLOW_IPS: "*"
    command: sh -c "alembic upgrade head && python seed.py && uvicorn app.main:app --reload --host 0.0.0.0"
    ports:
      - "127.0.0.1:8000:8000"
    volumes:
      - ./backend:/app
    depends_on:
      db:
        condition: service_healthy
`, {
      25: 'Хост db — имя сервиса Compose; psycopg — драйвер PostgreSQL для SQLAlchemy.',
      51: '&& запускает следующий шаг только после успеха предыдущего: миграции → seed → Uvicorn.',
      55: 'Bind-mount подключает исходники с компьютера: --reload видит правки без пересборки образа.',
      58: 'Compose дожидается именно healthy от healthcheck базы.',
    }, [
      '`alembic upgrade head` приводит схему к последней версии.',
      '`python seed.py` добавляет справочники и демо-данные только по правилам идемпотентности.',
      '`uvicorn app.main:app` импортирует переменную `app` из `backend/app/main.py`.',
    ], [
      'Это главная стартовая цепочка backend.',
      'Сначала Alembic создаёт или обновляет таблицы. Затем сид наполняет их. И только если обе команды успешны, Uvicorn поднимает API.',
      'Если миграция упала, символы и-и не запустят следующий шаг, и причина останется в логах.',
    ]),
    codeSlide('Compose: Nuxt и публичная точка входа', 'docker-compose.yml', 60, String.raw`
  frontend:
    build: ./frontend
    environment:
      API_BASE: http://backend:8000
      NUXT_PUBLIC_PASSWORD_MIN_LENGTH: \${PASSWORD_MIN_LENGTH:-15}
      WATCH_POLLING: \${WATCH_POLLING:-true}
    ports:
      - "3000:3000"
    volumes:
      - ./frontend:/app
      - /app/node_modules
    depends_on:
      - backend
`, {
      63: 'Внутренний адрес API знает сервер Nuxt; браузеру он не нужен.',
      65: 'Одна настройка длины пароля передаётся из backend-конфигурации во frontend.',
      65: 'Polling нужен для отслеживания файлов при bind-mount на Windows.',
      68: 'Порт 3000 доступен на всех интерфейсах хоста; это наружная точка сайта.',
      71: 'Анонимный том защищает node_modules контейнера от перекрытия каталогом хоста.',
    }, [
      'Frontend зависит от запущенного backend, а backend уже ждёт здоровую базу.',
      'Исходники монтируются в `/app`, а зависимости остаются в отдельном контейнерном томе.',
      'Поэтому разработка идёт в привычных файлах на Windows, а выполняется код в Linux-контейнере.',
    ], 'Остался frontend. Ему нужен внутренний адрес backend для proxy и режим опроса файлов для Windows. Порт три тысячи — единственный, который Compose открывает на всех интерфейсах.'),
    codeSlide('Nuxt: один proxy вместо настройки CORS', 'frontend/nuxt.config.ts', 1, String.raw`
const apiBase = process.env.API_BASE || 'http://localhost:8000'
const usePolling = process.env.WATCH_POLLING === 'true'

export default defineNuxtConfig({
  compatibilityDate: '2025-09-01',
  devtools: { enabled: false },
  css: ['~/assets/css/main.css'],
  app: {
    head: {
      htmlAttrs: { lang: 'ru' },
      meta: [
        { name: 'viewport', content: 'width=device-width, initial-scale=1, viewport-fit=cover' },
        { name: 'description', content: 'Гостиница Kivana в центре Ярославля: номера от эконома до апартаментов, завтрак, парковка.' },
        { name: 'theme-color', content: '#103e2d' },
      ],
      link: [
        { rel: 'icon', type: 'image/svg+xml', href: '/favicon.svg' },
        { rel: 'preload', href: '/fonts/manrope-400.ttf', as: 'font', type: 'font/ttf', crossorigin: 'anonymous' },
        { rel: 'preload', href: '/fonts/manrope-700.ttf', as: 'font', type: 'font/ttf', crossorigin: 'anonymous' },
      ],
    },
  },
  runtimeConfig: {
    public: { passwordMinLength: 15 },
  },
  routeRules: {
    '/api/**': { proxy: \`\${apiBase}/api/**\` },
  },
  vite: { server: { watch: { usePolling } } },
  watchers: { chokidar: { usePolling } },
})
`, {
      3: 'В Docker API_BASE=http://backend:8000; вне контейнера подходит localhost:8000.',
      10: 'Глобальный CSS подключается ко всем страницам; ~ указывает на frontend/app.',
      14: 'Правило /api/** перехватывает API-запросы и передаёт их Nitro на FastAPI.',
      16: 'usePolling включается только при WATCH_POLLING=true.',
    }, [
      'Nitro — серверный движок Nuxt: он рендерит страницы и здесь работает обратным proxy.',
      'Браузер всегда обращается к `localhost:3000/api/...`, то есть к тому же origin.',
      'CORS нужен для запросов между разными origin; здесь браузер таких запросов не делает.',
    ], [
      'Ключевое архитектурное решение — route rules.',
      'При серверном рендере запрос выполняет Nitro внутри Docker-сети. В браузере запрос тоже сначала попадает на Nitro, но уже через локалхост три тысячи.',
      'В обоих случаях код Vue пишет один относительный путь api. Ему не нужно знать, где живёт FastAPI.',
    ], { point: 'Cookie ставится для origin сайта, поэтому вход работает через тот же proxy без межсайтовых запросов.' }),
    slide('Что такое SSR и гидратация на практике', [
      'SSR: Nuxt выполняет страницу на сервере, дожидается `useFetch` и отдаёт уже наполненный HTML.',
      'Браузер показывает содержимое до загрузки всего JavaScript.',
      'Затем Vue выполняет гидратацию: связывает существующий HTML с реактивным состоянием и событиями.',
      'После этого переходы и фильтры работают как в одностраничном приложении, без полной перезагрузки.',
    ], [
      'SSR расшифровывается как серверный рендеринг.',
      'При первом открытии каталога Nuxt сам получает номера от FastAPI и вставляет карточки в HTML. Поэтому содержимое доступно раньше интерактивности и хорошо читается поисковиками.',
      'Гидратация оживляет этот HTML: после неё начинают работать фильтры, формы и клиентские переходы.',
      'Результат useFetch переносится в payload страницы, чтобы браузер не повторял тот же первый запрос без необходимости.',
    ], { visual: 'request' }),
    slide('Путь `GET /rooms` по настоящим файлам', [
      '1. `frontend/app/pages/rooms/index.vue` вызывает `useFetch<Room[]>("/api/rooms", { query })`.',
      '2. `frontend/nuxt.config.ts` передаёт `/api/rooms` на `http://backend:8000`.',
      '3. `backend/app/main.py` уже подключил роутер `rooms.router`.',
      '4. `backend/app/routers/rooms.py` строит SQL через SQLAlchemy и получает строки.',
      '5. `RoomOut` сериализует результат; Nuxt рендерит карточки `RoomCard`.',
    ], [
      'Соберём всю цепочку на примере каталога.',
      'Страница вызывает useFetch. Proxy передаёт запрос. Main подключает нужную группу маршрутов. Роутер читает базу. Pydantic формирует ответ. Nuxt превращает данные в HTML.',
      'Это основной навык чтения проекта: от экрана к странице, от адреса API к роутеру, от роутера к доменной функции и модели.',
    ], { visual: 'request' }),
    shotSlide('Swagger — автоматическая карта HTTP API', '27-swagger', [
      'FastAPI строит документацию из декораторов, типов аргументов и Pydantic-схем.',
      'На странице видны группы `hotel`, `rooms`, `bookings`, `auth`, `account`, `admin`.',
      'Каждый маршрут можно раскрыть и вызвать через «Try it out».',
      'Адрес `http://localhost:8000/docs` доступен только с локальной машины в текущем Compose.',
    ], [
      'Открой локалхост восемь тысяч, слеш docs. Это Swagger UI.',
      'Здесь удобно проверять контракт без интерфейса: параметры, тело запроса, схему ответа и коды ошибок.',
      'Документация не написана отдельным текстом: FastAPI генерирует её из того же кода, который обрабатывает запросы.',
    ], [[1, 20, 98, 10], [1, 35, 98, 20], [1, 57, 98, 12]]),
    slide('Типичные проблемы запуска и как их читать', [
      '`docker compose ps` — состояния и опубликованные порты.',
      '`docker compose logs backend` — миграции, сид, ошибки и console-письма.',
      '`curl http://localhost:8000/api/health` — проверка backend напрямую.',
      '`curl http://localhost:3000/api/health` — та же проверка через proxy Nuxt.',
      'Правки в `seed.py` не меняют уже существующие строки; для полного демо-сброса том удаляют осознанно.',
    ], [
      'Диагностику начинай по слоям. Сначала состояние контейнеров, затем лог конкретного сервиса.',
      'Health endpoint возвращает простой объект статус ок. Если он работает на восьми тысячах, но не на трёх тысячах, проблема относится к frontend или proxy.',
      'Если цена после правки сида не изменилась, это ожидаемо: сид не перезаписывает существующие номера.',
    ], { term: ['$|docker compose ps', '$|docker compose logs --tail=50 backend', '$|curl http://localhost:8000/api/health', '{"status":"ok"}', '$|curl http://localhost:3000/api/health', '{"status":"ok"}'] }),
    quizSlide('Проверка: архитектура и запросы', [
      { q: 'Зачем нужен Nitro proxy?', o: ['Для изображений', 'Один /api-путь работает при SSR и в браузере без CORS', 'Для хранения сессий'], a: 1, w: 'Nitro передаёт /api/** внутрь на FastAPI.' },
      { q: 'В каком порядке стартует backend?', o: ['Uvicorn → seed → миграции', 'Миграции → seed → Uvicorn', 'Seed → Uvicorn → миграции'], a: 1, w: 'Порядок задают && в command и depends_on для базы.' },
      { q: 'Что делает SSR?', o: ['Отдаёт наполненный HTML с сервера', 'Шифрует пароли', 'Заменяет PostgreSQL'], a: 0, w: 'После HTML Vue выполняет гидратацию и включает интерактивность.' },
      { q: 'Какой путь использует Vue для API?', o: ['http://db:5432', 'Абсолютный публичный адрес backend', 'Относительный /api/**'], a: 2, w: 'Адрес backend остаётся в конфигурации Nitro.' },
      { q: 'Где сохраняются данные PostgreSQL?', o: ['В JSON-файле frontend', 'В именованном томе db-data', 'В образе Nuxt'], a: 1, w: 'Том подключён к /var/lib/postgresql/data.' },
    ]),
    slide('Практика: докажи путь запроса', [
      'Открой `http://localhost:3000/rooms` и найди шесть карточек.',
      'Сравни `GET /api/rooms` напрямую и через порт 3000.',
      'В Swagger раскрой `GET /api/rooms/{slug}` и получи `lyuks`.',
      'В коде проследи цепочку: страница → proxy → main → rooms.py → RoomOut.',
    ], 'Закрепи урок практикой. Цель — не просто повторить команды, а увидеть один и тот же ответ на двух портах и связать его с конкретными файлами.', { visual: 'request', checklist: ['Каталог открыт и показывает данные', 'API проверен на портах 3000 и 8000', 'Swagger возвращает номер по slug', 'Цепочка файлов найдена в редакторе'] }),
  ],
})
