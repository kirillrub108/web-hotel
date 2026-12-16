window.LESSONS = []

window.lesson = function (config) {
  window.LESSONS.push(config)
}

window.slide = function (title, bullets, say, extra = {}) {
  return { t: title, b: bullets, say: Array.isArray(say) ? say : [say], ...extra }
}

window.shotSlide = function (title, image, bullets, say, boxes = [], extra = {}) {
  return { t: title, b: bullets, say: Array.isArray(say) ? say : [say], img: `screenshots/${image}.png`, boxes, ...extra }
}

window.codeSlide = function (title, file, start, source, marks, bullets, say, extra = {}) {
  const lines = source.replace(/^\n|\n$/g, '').replace(/\\`/g, '`').replace(/\\\$\{/g, '${').split('\n')
  const lineNumbers = window.SOURCE_LINES?.[`${file}:${start}`] || lines.map((_, i) => start + i)
  return {
    t: title,
    b: bullets,
    say: Array.isArray(say) ? say : [say],
    code: { file, start, lines, lineNumbers, marks },
    ...extra,
  }
}

window.quizSlide = function (title, questions, say = 'Проверьте себя. Выберите ответ — под вопросом появится объяснение.') {
  return { t: title, b: ['Ответьте на вопросы по уроку. Можно перечитать слайды стрелкой влево.'], say: [say], quiz: questions, visual: 'quiz' }
}

window.heroSlide = function (title, subtitle, tags, say) {
  return { t: title, b: [subtitle], say: Array.isArray(say) ? say : [say], hero: { title, subtitle, tags } }
}

const esc = value => String(value).replace(/[&<>"']/g, char => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[char])
window.esc = esc

window.pronounce = function (text) {
  const replacements = [
    [/\bFastAPI\b/g, 'фаст эй-пи-ай'], [/\bNuxt\b/g, 'накст'], [/\bVue\b/g, 'вью'],
    [/\bTypeScript\b/g, 'тайпскрипт'], [/\bJavaScript\b/g, 'джаваскрипт'], [/\bSQLAlchemy\b/g, 'эс-кью-эл алхеми'],
    [/\bPostgreSQL\b/g, 'постгрес'], [/\bPydantic\b/g, 'пайдантик'], [/\bAlembic\b/g, 'алембик'],
    [/\bDocker Compose\b/g, 'докер компоуз'], [/\bDocker\b/g, 'докер'], [/\bUvicorn\b/g, 'ювикорн'],
    [/\bArgon2id\b/g, 'аргон два ай-ди'], [/\bzxcvbn\b/g, 'зэ икс-си-ви-би-эн'], [/\bHTTP\b/g, 'эйч-ти-ти-пи'],
    [/\bHTTPS\b/g, 'эйч-ти-ти-пи-эс'], [/\bJSON\b/g, 'джейсон'], [/\bAPI\b/g, 'эй-пи-ай'],
    [/\bSSR\b/g, 'эс-эс-эр'], [/\bORM\b/g, 'о-эр-эм'], [/\bSQL\b/g, 'эс-кью-эл'], [/\bCRM\b/g, 'си-эр-эм'],
    [/\bHTML\b/g, 'эйч-ти-эм-эл'], [/\bCSS\b/g, 'си-эс-эс'], [/\bURL\b/g, 'ю-эр-эл'],
    [/\bASGI\b/g, 'эй-эс-джи-ай'], [/\bNFC\b/g, 'эн-эф-си'], [/\bNIST\b/g, 'нист'],
    [/\bSHA-?256\b/gi, 'ша двести пятьдесят шесть'], [/\bhttpOnly\b/g, 'эйч-ти-ти-пи онли'],
    [/\bSameSite\b/g, 'сейм сайт'], [/\buseFetch\b/g, 'юз фетч'], [/\buseState\b/g, 'юз стейт'],
    [/\bcomputed\b/g, 'компьютед'], [/\bwatch\b/g, 'вотч'], [/\breactive\b/g, 'риэктив'], [/\bref\b/g, 'рэф'],
    [/\bcommit\b/g, 'коммит'], [/\brollback\b/g, 'ролбэк'], [/\bflush\b/g, 'флаш'],
    [/\bpytest\b/g, 'пайтест'], [/\bSwagger\b/g, 'сваггер'], [/\bResend\b/g, 'рисенд'],
    [/\bfrontend\b/gi, 'фронтенд'], [/\bbackend\b/gi, 'бэкенд'], [/\bmiddleware\b/gi, 'мидлвэр'],
  ]
  return replacements.reduce((result, [pattern, replacement]) => result.replace(pattern, replacement), text)
}

function svgOpen() {
  return '<svg viewBox="0 0 900 560" role="img" aria-label="Схема"><defs><marker id="arrow" markerWidth="10" markerHeight="10" refX="8" refY="3" orient="auto"><path d="M0,0 L0,6 L9,3 z" fill="currentColor" class="arrow-head"/></marker></defs><style>.arrow-head{fill:#176b4b}</style>'
}

function box(x, y, w, h, title, subtitle = '', accent = false) {
  return `<rect class="box${accent ? ' box-accent' : ''}" x="${x}" y="${y}" width="${w}" height="${h}" rx="16"/><text class="title" x="${x + w / 2}" y="${y + 37}" text-anchor="middle" font-size="21">${esc(title)}</text>${subtitle.split('|').map((line, i) => `<text class="muted" x="${x + w / 2}" y="${y + 66 + i * 23}" text-anchor="middle" font-size="14">${esc(line)}</text>`).join('')}`
}

const diagrams = {
  stack: () => svgOpen() + box(40, 190, 180, 130, 'Браузер', 'HTML · CSS · JS|один адрес :3000') + '<path class="arrow" d="M220 255H285"/>' + box(285, 170, 230, 170, 'Nuxt 4', 'SSR · Vue 3|TypeScript · Nitro|proxy /api/**', true) + '<path class="arrow" d="M515 255H580"/>' + box(580, 170, 250, 170, 'FastAPI', 'Python · Pydantic|SQLAlchemy · Uvicorn', true) + '<path class="arrow" d="M705 340V420"/>' + box(580, 420, 250, 100, 'PostgreSQL 16', 'данные · транзакции|ограничения', true) + '<text class="muted" x="450" y="65" text-anchor="middle" font-size="18">Один сайт снаружи · три сервиса внутри Docker Compose</text></svg>',
  request: () => svgOpen() + box(35, 55, 175, 90, '1. Браузер', 'GET /rooms') + '<path class="arrow" d="M210 100H300"/>' + box(300, 45, 260, 110, '2. Nuxt / Nitro', 'pages/rooms/index.vue|useFetch(/api/rooms)', true) + '<path class="arrow" d="M560 100H650"/>' + box(650, 55, 210, 90, '3. FastAPI', 'routers/rooms.py') + '<path class="arrow" d="M755 145V230"/>' + box(650, 230, 210, 90, '4. PostgreSQL', 'SELECT … ORDER BY') + '<path class="arrow" d="M650 275H560"/>' + box(300, 230, 260, 90, '5. JSON → HTML', 'готовый SSR-документ', true) + '<path class="arrow" d="M300 275H210"/>' + box(35, 230, 175, 90, '6. Гидратация', 'Vue включает фильтры') + box(230, 405, 440, 95, 'Один origin', 'cookie работает · CORS не нужен|адрес backend скрыт внутри сети', true) + '</svg>',
  layers: () => svgOpen() + box(90, 35, 720, 75, 'routers/*.py', 'HTTP · доступ · коды ответов · commit', true) + '<path class="arrow" d="M450 110V145"/>' + box(90, 145, 340, 80, 'schemas.py', 'Pydantic · вход и выход|ошибки 422') + box(470, 145, 340, 80, 'Доменные модули', 'lifecycle · services|housekeeping · CRM') + '<path class="arrow" d="M450 225V260"/>' + box(90, 260, 340, 80, 'booking_rules.py', 'чистые функции|без Session и HTTP', true) + box(470, 260, 340, 80, 'models.py', 'SQLAlchemy|таблицы и связи') + '<path class="arrow" d="M450 340V375"/>' + box(250, 375, 400, 90, 'database.py → PostgreSQL', 'engine · SessionLocal · get_db', true) + '<text class="muted" x="450" y="520" text-anchor="middle" font-size="16">Зависимости идут вниз. Обратных импортов и циклов нет.</text></svg>',
  database: () => svgOpen() + box(330, 25, 240, 75, 'users', 'аккаунты · роли|CRM-статус', true) + box(35, 180, 190, 75, 'sessions', 'sha256 токена') + box(35, 315, 190, 75, 'email_tokens', 'почта · сброс') + box(355, 180, 190, 75, 'bookings', 'даты · цена|статус', true) + box(675, 180, 190, 75, 'rooms', 'каталог|цена · места') + box(245, 340, 210, 75, 'booking_events', 'история переходов') + box(500, 340, 190, 75, 'promos', 'акции · коды') + box(245, 465, 210, 70, 'service_orders', 'услуги и еда') + box(500, 465, 190, 70, 'housekeeping', 'расписание') + '<path class="line" d="M390 100L170 180M420 100L170 315M450 100V180M450 255L350 340M545 217H675M545 255L595 340M350 415V465M595 415V465"/><text class="muted" x="450" y="145" text-anchor="middle" font-size="14">11 таблиц · связи и ограничения защищают целостность</text></svg>',
  auth: () => svgOpen() + box(40, 195, 190, 120, 'Cookie', 'случайный токен|httpOnly|SameSite=Lax', true) + '<path class="arrow" d="M230 255H300"/>' + box(300, 175, 260, 160, 'get_current_user', 'SHA-256 токена|сессия не истекла|пользователь активен', true) + '<path class="arrow" d="M560 255H630"/>' + box(630, 35, 230, 90, 'require_user', 'иначе 401') + box(630, 220, 230, 105, 'require_verified', 'email подтверждён|иначе 403') + box(630, 425, 230, 90, 'require_admin', 'role = admin|иначе 403') + '<path class="line" d="M560 215L630 80M560 255H630M560 295L630 470"/><text class="muted" x="450" y="530" text-anchor="middle" font-size="15">В базе — только хэш. Выход удаляет строку сессии.</text></svg>',
  booking: () => svgOpen() + box(35, 205, 175, 110, 'pending', 'заявка создана|гостем', true) + '<path class="arrow" d="M210 230H330"/>' + box(330, 65, 205, 100, 'confirmed', 'система или|администратор', true) + '<path class="arrow" d="M210 285L330 390"/>' + box(330, 390, 205, 100, 'declined', 'система или|администратор') + '<path class="arrow" d="M210 265L610 255"/>' + box(610, 205, 220, 110, 'cancelled', 'гость до дедлайна|администратор', true) + '<path class="arrow" d="M535 115L610 230"/>' + box(330, 225, 205, 90, 'Побочные действия', 'журнал · письмо|уборки · заказы') + '<text class="muted" x="450" y="525" text-anchor="middle" font-size="15">Разрешённые пути задаёт TRANSITIONS. Остальные получают 409.</text></svg>',
  frontend: () => svgOpen() + box(30, 35, 210, 90, 'pages/', 'адрес → страница|файловый роутинг', true) + box(255, 35, 210, 90, 'components/', 'форма · диалог|бейдж · таймлайн') + box(480, 35, 190, 90, 'composables/', 'общее состояние') + box(695, 35, 175, 90, 'utils/', 'формат · ошибки') + box(145, 210, 250, 100, 'useFetch', 'SSR + гидратация|чтение данных', true) + box(505, 210, 250, 100, '$fetch', 'POST · PATCH|действия пользователя', true) + '<path class="arrow" d="M270 310V390M630 310V390"/>' + box(280, 390, 340, 100, '/api/**', 'относительный путь|Nitro proxy → FastAPI', true) + '<path class="line" d="M135 125L270 210M360 125V210M575 125L630 210M780 125L630 210"/></svg>',
  services: () => svgOpen() + box(45, 60, 230, 110, 'Подтверждение', 'брони', true) + '<path class="arrow" d="M275 115H355"/>' + box(355, 45, 235, 140, 'create_stay_tasks', 'daily между датами|checkout на выезд|слот morning', true) + '<path class="arrow" d="M590 115H665"/>' + box(665, 60, 195, 110, 'Расписание', 'утро · день|вечер · DND') + box(45, 335, 230, 110, 'Заказ услуги', 'new|время · снимок цены', true) + '<path class="arrow" d="M275 390H355"/>' + box(355, 335, 235, 110, 'accepted', 'администратор|принял заказ', true) + '<path class="arrow" d="M590 390H665"/>' + box(665, 335, 195, 110, 'done', 'выполнен|история сохранена') + '<path class="line" d="M160 445V510H740V445"/><text class="muted" x="450" y="535" text-anchor="middle" font-size="15">Отмена брони снимает будущие уборки и открытые заказы.</text></svg>',
  tests: () => svgOpen() + box(45, 195, 220, 130, 'Тест', 'отдельная база|kivana_test', true) + '<path class="arrow" d="M265 260H335"/>' + box(335, 175, 250, 170, 'Транзакция', 'savepoint|commit внутри теста|откат после него', true) + '<path class="arrow" d="M585 260H655"/>' + box(655, 195, 205, 130, 'Чистое состояние', 'следующий тест|независим', true) + box(200, 35, 500, 75, 'Перед импортом приложения', 'DATABASE_URL · MAIL_BACKEND=memory · SEED_DEMO=false') + box(200, 420, 500, 80, '346 проверок', 'API · пароли · правила · гонки · CRM · услуги') + '<text class="muted" x="450" y="535" text-anchor="middle" font-size="15">Рабочая база kivana не изменяется тестами.</text></svg>',
  quiz: () => svgOpen() + box(205, 100, 490, 285, 'Время проверить понимание', 'Выберите ответы справа.|После выбора появится объяснение.|Ошибаться можно: это часть обучения.', true) + '<text class="title" x="450" y="455" text-anchor="middle" font-size="24">Знание = объяснить своими словами</text></svg>',
}

window.DIAGRAM_GUIDE = {
  stack: {
    text: ['Браузер слева — единственная точка, с которой работает пользователь.', 'Стрелка в Nuxt показывает запрос страницы или /api; Nuxt отдаёт HTML и проксирует API.', 'Стрелка в FastAPI — внутренний HTTP-вызов; вертикальная стрелка вниз — SQL к PostgreSQL.', 'Цветом выделены серверные сервисы; внешний Resend в этой упрощённой схеме не участвует.'],
    say: 'Читаем схему слева направо: браузер обращается к Nuxt, Nuxt проксирует запрос в FastAPI, а вертикальная стрелка вниз показывает обращение backend к PostgreSQL.',
  },
  request: {
    text: ['Верхний ряд слева направо — запрос: браузер → Nuxt → FastAPI.', 'Узел PostgreSQL справа внизу — выполнение SQL.', 'Нижний ряд справа налево — ответ: JSON превращается в HTML, затем Vue оживляет страницу.', 'Плашка «Один origin» объясняет, почему cookie проходит через proxy и CORS не нужен.'],
    say: 'Верхний ряд показывает путь запроса слева направо. Нижний ряд показывает ответ справа налево. Плашка внизу напоминает, что браузер всегда общается с одним origin через proxy.',
  },
  layers: {
    text: ['Верхний блок routers принимает HTTP и владеет commit.', 'Второй ряд делит проверку Pydantic и доменные операции.', 'Ниже чистые правила и ORM-модели; самый нижний блок — подключение к базе.', 'Стрелки вниз означают направление зависимостей; обратных вызовов от базы к HTTP нет.'],
    say: 'Схема читается сверху вниз. Роутер вызывает схемы и доменные модули, затем используются правила и модели, а в самом низу находится база. Стрелки показывают направление зависимостей.',
  },
  database: {
    text: ['Центральная bookings соединяет пользователя и номер.', 'Верхний users связан с sessions и email_tokens слева.', 'booking_events, promos, service_orders и housekeeping вокруг брони хранят историю и обслуживание.', 'Линии обозначают связи по внешним ключам; rooms справа независимо описывает каталог.'],
    say: 'В центре находится бронь. Она связывает пользователя сверху и номер справа. Остальные линии показывают журнал, акции, заказы и уборки, которые относятся к этой брони.',
  },
  auth: {
    text: ['Cookie слева передаёт исходный токен только по HTTP.', 'Центральный get_current_user хэширует его и проверяет сессию, срок и активность.', 'Три блока справа — нарастающие уровни: вход, подтверждённый email и роль admin.', 'Линии вправо ведут к 401 или 403 при отказе; выход удаляет строку сессии.'],
    say: 'Схема идёт от cookie слева к проверке пользователя в центре. Вправо выходят три уровня доступа: обычный вход, подтверждённая почта и администратор.',
  },
  booking: {
    text: ['pending слева — обязательная точка создания заявки.', 'Верхняя confirmed и нижняя declined — решения системы или администратора.', 'cancelled справа доступен из pending или confirmed с ограничениями по времени.', 'Центральный блок перечисляет побочные действия change_status; отсутствие стрелки означает запрещённый переход.'],
    say: 'Все заявки начинаются с pending слева. Стрелки ведут к подтверждению, отклонению или отмене. Центральный блок перечисляет действия, которые переход выполняет вместе со сменой статуса.',
  },
  frontend: {
    text: ['Верхний ряд — исходники: страницы, компоненты, composables и утилиты.', 'Средний ряд разделяет чтение через useFetch и действия через $fetch.', 'Линии от исходников показывают, какой механизм они используют.', 'Нижний /api/** — общий выход в Nitro proxy и далее в FastAPI.'],
    say: 'Сверху показаны исходники frontend. В середине два способа обратиться к API: чтение через useFetch и действия через доллар fetch. Обе стрелки сходятся к proxy внизу.',
  },
  services: {
    text: ['Верхняя цепочка показывает создание расписания после подтверждения брони.', 'create_stay_tasks создаёт daily и checkout; последний блок делит день по слотам.', 'Нижняя цепочка — заказ: new → accepted → done.', 'Линия внизу напоминает: отмена брони влияет на обе цепочки и снимает открытую работу.'],
    say: 'Верхняя цепочка показывает создание уборок после подтверждения. Нижняя ведёт заказ от нового к принятому и выполненному. Общая линия внизу связывает обе цепочки с отменой брони.',
  },
  tests: {
    text: ['Верхний блок задаёт окружение до импорта приложения.', 'Основная цепочка: тест → транзакция с savepoint → чистое состояние следующего теста.', 'Стрелки показывают выполнение и откат, а не поток пользовательских данных.', 'Нижний блок перечисляет покрытие; рабочая база kivana остаётся отдельно.'],
    say: 'Верхний блок подготавливает тестовое окружение. Основная цепочка показывает, что каждый тест работает внутри транзакции и заканчивается откатом, поэтому следующий тест получает чистое состояние.',
  },
  quiz: {
    text: ['Центральная карточка — инструкция к самопроверке.', 'Варианты находятся справа от схемы; выбор сразу показывает объяснение.', 'Зелёная рамка отмечает правильный ответ, красная — выбранную ошибку.', 'Возврат стрелкой влево позволяет перечитать материал и ответить снова.'],
    say: 'Эта схема обозначает самопроверку. Выбирай варианты справа, читай объяснение под вопросом и возвращайся к предыдущим слайдам, если ответ оказался неверным.',
  },
}

window.renderDiagram = name => `<div class="diagram">${(diagrams[name] || diagrams.stack)()}</div>`
