lesson({
  id: 'booking-ui',
  short: '08 Форма',
  title: '08 · Сквозной frontend-сценарий: номер, живая цена и отправка брони',
  slides: [
    heroSlide('Форма бронирования изнутри', 'Динамический маршрут, условный доступ, живой quote, защита от устаревших ответов, submit и адаптивная кнопка.', ['[slug].vue', 'BookingForm.vue', 'watch', 'quote', 'IntersectionObserver'], 'Восьмой урок соединяет frontend и backend в одном сквозном сценарии. Разберём форму брони от открытия страницы до результата.'),
    shotSlide('Три состояния боковой панели', '04-room-guest', [
      'Нет пользователя: приглашение войти и ссылка с `next` обратно на номер.',
      'Пользователь без подтверждённого email: отдельная плашка вместо формы.',
      'Подтверждённый пользователь: компонент `BookingForm`.',
      'Если `room.is_available=false`, все эти ветки заменяются сообщением о снятии с продажи.',
    ], [
      'Боковая панель — хороший пример условного рендера Vue.',
      'В template последовательно стоят v-if для недоступности, v-else-if для гостя без входа, затем для неподтверждённой почты, и v-else для формы.',
      'Одновременно видна ровно одна ветка. Данные пользователя приходят из общего use Current User.',
    ], [[60, 19, 30, 41]]),
    codeSlide('Динамический номер и ошибки страницы', 'frontend/app/pages/rooms/[slug].vue', 4, String.raw`
const route = useRoute()
const slug = route.params.slug as string
const { user } = useCurrentUser()

const { data: room, error } = await useFetch<Room>('/api/rooms/' + slug)

if (!room.value) {
  throw error.value?.statusCode === 404
    ? createError({ statusCode: 404, message: 'Номер не найден', fatal: true })
    : createError({ statusCode: 503, message: 'Сайт временно недоступен', fatal: true })
}

useHead({ title: room.value.name + ' — Kivana' })
`, {
      4: 'useRoute возвращает текущий маршрут; params.slug соответствует имени [slug].vue.',
      5: 'as string нужен TypeScript: параметр маршрута может иметь более широкий тип.',
      8: 'await нужен для SSR: HTML строится после ответа API.',
      10: 'Отсутствие данных не всегда 404; ошибка сети превращается в 503.',
      11: 'fatal:true отдаёт полноценную страницу error.vue.',
      16: 'useHead обновляет title вкладки.',
    }, [
      'Адрес номера превращается в API-запрос без ручной таблицы маршрутов.',
      'Если backend знает, что такого slug нет, страница показывает 404. Если сервер недоступен, честнее показать временную 503.',
      'Это различие помогает пользователю и правильно сообщает состояние поисковой системе.',
    ], 'Динамическая страница получает slug из адреса. После useFetch проверяется не только сам room, но и причина ошибки.'),
    codeSlide('Липкая мобильная кнопка управляется видимостью', 'frontend/app/pages/rooms/[slug].vue', 18, String.raw`
const aside = ref<HTMLElement | null>(null)
const isAsideVisible = ref(false)
const isFooterVisible = ref(false)
const showStickyCta = computed(() => room.value?.is_available && !isAsideVisible.value && !isFooterVisible.value)

onMounted(() => {
  const observe = (el: Element | null | undefined, flag: Ref<boolean>) => {
    if (!el) return
    new IntersectionObserver(([entry]) => (flag.value = Boolean(entry?.isIntersecting))).observe(el)
  }
  observe(aside.value, isAsideVisible)
  observe(document.querySelector('footer'), isFooterVisible)
})
`, {
      18: 'ref<HTMLElement | null> описывает ссылку на DOM-элемент aside.',
      21: 'CTA виден только для доступного номера, когда форма и подвал вне экрана.',
      23: 'onMounted нужен, потому что IntersectionObserver существует только в браузере, не при SSR.',
      25: 'Observer меняет ref при пересечении элемента с viewport.',
      28: 'Наблюдаются форма и footer: дублирующая кнопка исчезает рядом с ними.',
    }, [
      'На экране уже 1024 px появляется нижняя липкая кнопка.',
      'Она ведёт к якорю booking, но не перекрывает саму форму или подвал. За этим следят два Intersection Observer.',
      'CSS добавляет safe-area и скрывает элемент через visibility, чтобы невидимая кнопка не получала фокус.',
    ], 'Это пример браузерного API внутри Vue. Состояние по-прежнему реактивное: observer меняет ref, а computed решает, показывать ли кнопку.'),
    shotSlide('Форма: профиль, даты, гости, комментарий и промокод', '13-booking-form', [
      'Имя и телефон предзаполняются из профиля, но остаются редактируемыми для снимка брони.',
      'Даты ограничены `min`, а гостей — вместимостью номера на уровне удобства.',
      'Комментарий заранее предупреждает о ручной проверке.',
      'Кнопка неактивна, пока свежая котировка не подтвердила доступность.',
    ], [
      'После входа появляется полная форма.',
      'Предзаполнение экономит ввод, но отправленные значения сохраняются именно в брони, поэтому позднейшая смена профиля её не перепишет.',
      'Ограничения input улучшают работу, а окончательные проверки всё равно выполняют Pydantic и роутер.',
    ], [[61, 21, 30, 53]]),
    codeSlide('Состояние формы: входные данные и результат', 'frontend/app/components/BookingForm.vue', 4, String.raw`
const props = defineProps<{ room: Room }>()

const { user } = useCurrentUser()
const today = hotelToday()

const form = reactive({
  guest_name: user.value?.full_name ?? '',
  phone: user.value?.phone ?? '',
  check_in: '',
  check_out: '',
  guests: 1,
  comment: '',
})

const promoInput = ref('')
const appliedCode = ref('')
const promoError = ref('')

const { data: offers } = useFetch<Promo[]>('/api/account/promos', { default: () => [], immediate: Boolean(user.value) })
const roomOffers = computed(() => offers.value.filter(offer => offer.room_id === null || offer.room_id === props.room.id))

const selectedOffer = computed({
  get: () => roomOffers.value.find(offer => offer.code === appliedCode.value)?.code ?? '',
  set: (code: string) => {
    promoInput.value = code
    appliedCode.value = code
  },
})

function applyPromo(): void {
  appliedCode.value = promoInput.value.trim()
}

const errors = ref<Record<string, string>>({})
const serverError = ref('')
const isSending = ref(false)
const result = ref<Booking | null>(null)

const quote = ref<Quote | null>(null)
const quoteError = ref('')
let quoteRequest = 0
`, {
      4: 'Родитель передаёт текущий номер как typed prop.',
      10: 'reactive хранит весь объект формы; v-model меняет его поля.',
      11: 'Оператор ?? подставляет пустую строку только при null или undefined.',
      20: 'promoInput — набранный текст, appliedCode — фактически применённый код.',
      41: 'Record<string, string> хранит ошибки по именам полей.',
      44: 'result=null показывает форму; объект Booking переключает её на итог.',
      48: 'Счётчик quoteRequest понадобится для отбрасывания устаревшего ответа.',
    }, [
      'Форма разделяет несколько видов состояния: поля, ошибки, отправку, котировку и результат.',
      'Разделение promo input и applied code важно: просто набранный символ не должен молча менять цену до нажатия «Применить».',
      'Результат сразу содержит статус и причины, полученные от backend.',
    ], 'Здесь видны все переменные, которые управляют экраном. Vue template лишь отображает их текущее состояние.'),
    codeSlide('Живая котировка: watch реагирует на четыре значения', 'frontend/app/components/BookingForm.vue', 52, String.raw`
watch(
  () => [form.check_in, form.check_out, form.guests, appliedCode.value] as const,
  async ([checkIn, checkOut, guests, promoCode]) => {
    quote.value = null
    quoteError.value = ''
    promoError.value = ''
    if (!checkIn || !checkOut || checkOut <= checkIn || guests < 1) {
      return
    }
    const request = ++quoteRequest
    try {
      const fresh = await $fetch<Quote>(\`/api/rooms/\${props.room.slug}/quote\`, {
        query: { check_in: checkIn, check_out: checkOut, guests, ...(promoCode ? { promo_code: promoCode } : {}) },
      })
      if (request === quoteRequest) {
        quote.value = fresh
      }
    }
    catch (error) {
      if (request === quoteRequest) {
        const message = apiErrorMessage(error, 'Не удалось рассчитать стоимость. Проверьте даты.')
        if (promoCode && (error as { statusCode?: number }).statusCode === 400) {
          promoError.value = message
        }
        else {
          quoteError.value = message
        }
      }
    }
  },
)
`, {
      52: 'watch наблюдает за источником: массивом двух дат, гостей и применённого промокода.',
      55: 'До нового ответа старая цена скрывается, чтобы не показать её для новых дат.',
      58: 'Неполный или заведомо неверный набор не отправляется на сервер.',
      61: 'Каждый новый запрос увеличивает номер.',
      63: 'Quote запрашивает тот же endpoint, который использует серверный расчёт цены.',
      66: 'Только ответ с текущим номером имеет право обновить quote.',
      74: '400 при промокоде показывается рядом с кодом; остальные ошибки — у котировки.',
    }, [
      'Представь быструю смену дат: первый запрос может вернуться позже второго.',
      'Без счётчика старый ответ перезаписал бы новую цену. Здесь request не совпадает с последним quote Request и отбрасывается.',
      'Это решение защищает от гонки ответов без дополнительной библиотеки.',
    ], 'Watch запускает асинхронную функцию при каждом изменении. Главная деталь — номер запроса: на экран попадает только самый свежий ответ.', { point: 'Счётчик quoteRequest предотвращает отображение цены от прежних дат.' }),
    codeSlide('Доступность кнопки и локальная валидация', 'frontend/app/components/BookingForm.vue', 85, String.raw`
const canSubmit = computed(() => quote.value?.available === true && !isSending.value)

function validate(): boolean {
  const found: Record<string, string> = {}
  if (form.guest_name.trim().length < 2) {
    found.guest_name = 'Укажите имя полностью'
  }
  const phoneDigits = form.phone.replace(/\D/g, '').length
  if (phoneDigits < 10 || phoneDigits > 15) {
    found.phone = 'Укажите телефон полностью, например +7 900 000-00-00'
  }
  errors.value = found
  return Object.keys(found).length === 0
}
`, {
      86: 'Строгое ===true не пропускает ни null, ни undefined, ни unavailable.',
      86: 'Во время отправки повторная отправка блокируется.',
      88: 'Локальная validate даёт мгновенную обратную связь до сети.',
      93: 'Регулярное выражение \D убирает всё, кроме цифр телефона.',
      97: 'Объект ошибок сразу отображается под соответствующими input.',
    }, [
      'Кнопка активна только при available true и отсутствии текущей отправки.',
      'Но даже активная кнопка не является проверкой безопасности. Backend снова проверит доступность, даты и вместимость.',
      'Локальная валидация совпадает с серверной по смыслу и просто сокращает ожидание ошибки.',
    ], 'Can Submit — вычисляемое разрешение, а validate — быстрая проверка имени и телефона. Сервер остаётся окончательным арбитром.'),
    codeSlide('Submit: тело POST совпадает с `BookingCreate`', 'frontend/app/components/BookingForm.vue', 101, String.raw`
async function submit(): Promise<void> {
  serverError.value = ''
  if (!validate()) {
    return
  }

  isSending.value = true
  try {
    result.value = await $fetch<Booking>('/api/bookings', {
      method: 'POST',
      body: {
        room_id: props.room.id,
        guest_name: form.guest_name.trim(),
        phone: form.phone.trim(),
        check_in: form.check_in,
        check_out: form.check_out,
        guests: form.guests,
        comment: form.comment.trim() || null,
        promo_code: appliedCode.value || null,
      },
    })
  }
  catch (error) {
    errors.value = apiFieldErrors(error)
    serverError.value = apiErrorMessage(error, 'Не удалось отправить заявку. Попробуйте ещё раз или позвоните нам.')
  }
  finally {
    isSending.value = false
  }
}
`, {
      103: 'При локальной ошибке сетевой запрос не выполняется.',
      107: 'isSending блокирует повторный клик на время await.',
      109: 'Успешный ответ сразу становится result и меняет экран.',
      112: 'Имена полей повторяют Pydantic BookingCreate.',
      118: 'Пустые comment и promo превращаются в null.',
      123: 'Серверные 422 распределяются по полям, остальное выводится общей плашкой.',
      127: 'finally снимает индикатор отправки и при успехе, и при ошибке.',
    }, [
      'После POST backend может вернуть confirmed, pending или declined.',
      'Все три ответа являются созданной бронью с 201 и объектом Booking. Поэтому форма показывает результат, а не считает ручной разбор сетевой ошибкой.',
      'Ссылка «Открыть бронь» ведёт на уже знакомый маршрут account bookings id.',
    ], 'Submit собирает тело запроса и обрабатывает обе стороны: успешный объект результата или понятные ошибки API.'),
    shotSlide('Результат: пользователь видит решение и причины', '10-account', [
      '`result.status=confirmed` — текст о подтверждении и письме.',
      '`pending` — перечень всех причин ручной проверки.',
      '`declined` — понятные причины без раскрытия внутренней блокировки.',
      'Кабинет позже получает ту же бронь через отдельный API и показывает историю.',
    ], [
      'После успешного POST форма заменяется итогом через v-if result.',
      'Статусный бейдж использует общий словарь STATUS LABELS, поэтому подписи одинаковы в форме, кабинете и админке.',
      'Дальше гость открывает карточку и видит уже сохранённые события, услуги и уборки.',
    ]),
    slide('Сквозная цепочка формы в одном объяснении', [
      'Пользователь меняет дату → `watch` вызывает `GET /quote`.',
      'FastAPI проверяет `StayIn`, свободные даты, promo и вызывает `calculate_price`.',
      'Vue получает свежий `Quote`, показывает цену и разрешает submit.',
      'POST проходит `BookingCreate`, проверки роутера, `submit_booking`, `decide`, `change_status`.',
      'Один ответ `Booking` обновляет экран; база уже содержит снимок и журнал.',
    ], [
      'Теперь вся форма собирается в одну цепочку.',
      'Сначала только чтение котировки. Затем отдельное создание. Это важно: расчёт цены не резервирует номер, а запись происходит только в POST.',
      'При параллельном конфликте база всё равно защитит даты, а форма получит 409 и понятное сообщение.',
    ], { visual: 'request' }),
    quizSlide('Проверка: форма и живой расчёт', [
      { q: 'Зачем нужен quoteRequest?', o: ['Для пароля', 'Чтобы старый асинхронный ответ не заменил свежий', 'Для номера брони'], a: 1, w: 'Совпадает только номер последнего запроса.' },
      { q: 'Когда активна кнопка брони?', o: ['Всегда', 'При quote.available=true и отсутствии отправки', 'После ввода только имени'], a: 1, w: 'Форма ждёт подтверждение доступности от API.' },
      { q: 'Что означает pending в ответе POST?', o: ['Сетевая ошибка', 'Бронь создана и ждёт администратора', 'Номер не найден'], a: 1, w: 'Это успешное создание с 201 и объектом Booking.' },
      { q: 'Почему observer вызывается в onMounted?', o: ['DOM и IntersectionObserver доступны в браузере', 'Так требует PostgreSQL', 'Для хэширования'], a: 0, w: 'При SSR этих браузерных объектов нет.' },
      { q: 'Какие значения попадают в тело брони?', o: ['Только цена', 'Поля BookingCreate, включая room_id, даты и контакты', 'HTML страницы'], a: 1, w: 'Цену сервер считает сам, а не доверяет итогу из браузера.' },
    ]),
    slide('Практика: проследи запросы в инструментах разработчика', [
      'Открой страницу номера под Анной и включи Network в браузере.',
      'Измени даты: найди `GET /quote`, параметры и JSON с `total`.',
      'Примени `KIVANA-10`, если код доступен, и сравни `discount`.',
      'Быстро смени даты несколько раз и проверь, что итог соответствует последнему выбору.',
      'Отправь тестовую заявку только если готов создать запись в демо-базе.',
    ], 'В этой практике главное — увидеть сетевые запросы. До отправки брони можно сколько угодно менять даты и читать котировки. Создание записи делай только осознанно.', { visual: 'request', checklist: ['Найден GET quote', 'Проверен расчёт total', 'Проверен свежий ответ после быстрых изменений', 'Прослежен POST до результата'] }),
  ],
})
