lesson({
  id: 'frontend',
  short: '07 Nuxt',
  title: '07 · Frontend с нуля: Nuxt 4, Vue 3, TypeScript и адаптивный CSS',
  slides: [
    heroSlide('Frontend: от реактивного значения до страницы', 'Файловый роутинг, SFC-компоненты, props, ref и computed, TypeScript-контракты, SSR-запросы и mobile-first CSS.', ['Nuxt 4', 'Vue 3', 'TypeScript', 'Composition API', 'CSS'], 'Седьмой урок — frontend. Мы начнём с устройства Vue-компонента и закончим тем, как Nuxt связывает страницы, состояние, API и адаптивную вёрстку.'),
    slide('Что решают Nuxt, Vue и TypeScript по отдельности', [
      'Vue описывает интерфейс компонентами и автоматически обновляет DOM при смене состояния.',
      'Nuxt добавляет файловый роутинг, SSR, автоимпорты, сервер Nitro и сборку.',
      'TypeScript добавляет статические типы: ошибочное поле или неправильный ответ видны во время разработки.',
      'Обычный CSS с переменными и scoped-стилями заменяет UI-kit: визуальная система остаётся в проекте.',
    ], [
      'Vue отвечает на вопрос «как отрисовать и оживить компонент».',
      'Nuxt отвечает «как собрать из компонентов полноценное приложение с адресами и серверным рендером».',
      'TypeScript помогает заранее проверить форму данных. Он не меняет JSON во время выполнения, но ловит несовместимость до запуска.',
    ], { visual: 'frontend' }),
    slide('Файловый роутинг: адрес виден по имени файла', [
      '`pages/index.vue` → `/`; `pages/rooms/index.vue` → `/rooms`.',
      '`pages/rooms/[slug].vue` → `/rooms/:slug`; значение читается через `useRoute()`.',
      '`pages/account/bookings/[id].vue` → карточка конкретной брони.',
      '`NuxtLink` делает клиентский переход без полной перезагрузки; `NuxtPage` показывает текущую страницу.',
    ], [
      'В Nuxt не нужно вручную составлять большую таблицу маршрутов.',
      'Каталоги и имена Vue-файлов сами становятся адресами. Квадратные скобки обозначают динамический параметр.',
      'Например, страница rooms, квадратные скобки slug, получает люкс из адреса и запрашивает нужную запись API.',
    ], { visual: 'frontend' }),
    codeSlide('Корневой компонент: один каркас для всех страниц', 'frontend/app/app.vue', 1, String.raw`
<script setup lang="ts">
await useCurrentUser().load()
</script>

<template>
  <a class="skip-link" href="#main-content">Перейти к содержанию</a>
  <AppHeader />
  <main id="main-content" tabindex="-1">
    <NuxtPage />
  </main>
  <AppFooter />
</template>

<style>
#__nuxt {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
  min-height: 100dvh;
}

main {
  flex: 1 0 auto;
  min-height: 60vh;
}
</style>
`, {
      2: 'Пользователь загружается один раз до содержимого приложения; cookie пробрасывается при SSR.',
      6: 'Skip-link помогает клавиатурной навигации сразу перейти к main.',
      7: 'AppHeader виден на каждой странице.',
      9: 'NuxtPage — место, куда Nuxt подставляет текущий файл из pages.',
      16: 'Flex-колонка и flex:1 у main прижимают подвал даже на короткой странице.',
      20: 'dvh учитывает динамическую высоту мобильного viewport.',
    }, [
      'Single File Component объединяет script, template и style в одном `.vue`-файле.',
      'В app.vue находится общий макет: шапка, содержимое и подвал.',
      'Автоимпорты Nuxt позволяют использовать компоненты без длинного списка import.',
    ], 'Это корневой компонент. Он показывает типичную структуру Vue SFC: логика, разметка и стили находятся рядом.'),
    slide('Реактивность: `ref`, `reactive`, `computed`', [
      '`ref(0)` хранит одно изменяемое значение; в script его читают через `.value`, в template — без `.value`.',
      '`reactive({...})` делает реактивным объект формы целиком.',
      '`computed(() => ...)` кэширует производное значение и пересчитывает его при изменении зависимостей.',
      'Vue обновляет только связанные части DOM; ручной `querySelector` для обычной отрисовки не нужен.',
    ], [
      'Реактивность означает, что интерфейс зависит от состояния.',
      'Ref подходит для одного значения, reactive — для объекта формы. Computed не хранит независимую копию, а вычисляет результат из других значений.',
      'Например, число найденных номеров не меняют вручную: оно берётся из длины актуального массива.',
    ], { visual: 'frontend' }),
    codeSlide('Тип контракта: как TypeScript описывает API', 'frontend/app/types.ts', 13, String.raw`
export interface Room {
  id: number
  slug: string
  name: string
  description: string
  price_per_night: number
  capacity: number
  area: number
  amenities: string[]
  image: string
  is_available: boolean
}

export interface RoomForm {
  price_per_night: number
  description: string
  is_available: boolean
}

export type BookingStatus = 'pending' | 'confirmed' | 'declined' | 'cancelled'
export type DisplayStatus = BookingStatus | 'in_stay' | 'completed'
`, {
      13: 'interface фиксирует форму объекта Room.',
      18: 'Цена и вместимость — number, даты в JSON обычно приходят строками.',
      21: 'string[] — массив строк удобств.',
      23: 'boolean выражает доступность для новых броней.',
      27: 'Union type перечисляет все допустимые хранимые статусы.',
      28: 'DisplayStatus расширяет его вычисляемыми in_stay и completed.',
    }, [
      'Этот интерфейс повторяет `RoomOut` на backend.',
      'Если в шаблоне ошибочно написать `room.price`, TypeScript подскажет, что такого поля нет.',
      'Union типы не дают передать произвольную строку там, где ожидается известный статус.',
    ], 'TypeScript здесь — общий словарь между HTTP-ответом и шаблоном. Типы исчезают после компиляции, а проверку данных на сервере всё равно выполняет Pydantic.'),
    codeSlide('Компонент карточки: props и вычисляемые подписи', 'frontend/app/components/RoomCard.vue', 1, String.raw`
<script setup lang="ts">
import type { Room } from '~/types'

const props = defineProps<{ room: Room }>()
const capacityLabel = computed(() => props.room.capacity === 1 ? '1 гость' : \`до \${props.room.capacity} гостей\`)
const roomImage = computed(() => props.room.image.replace(/\.svg$/, '.avif'))
</script>

<template>
  <article class="card room">
    <NuxtLink :to="'/rooms/' + room.slug" class="room__image" :aria-label="room.name + ' — подробнее'">
      <img :src="roomImage" :alt="'Интерьер номера «' + room.name + '»'" width="1600" height="1067" loading="lazy">
    </NuxtLink>

    <div class="room__body">
      <div class="room__heading">
        <h3><NuxtLink :to="'/rooms/' + room.slug">{{ room.name }}</NuxtLink></h3>
        <NuxtLink class="room__arrow" :to="'/rooms/' + room.slug" :aria-label="'Подробнее о номере ' + room.name">
          <AppIcon name="arrow-up-right" :size="20" />
        </NuxtLink>
      </div>
      <div class="room__meta">
        <span><AppIcon name="users" :size="17" />{{ capacityLabel }}</span>
        <span><AppIcon name="area" :size="17" />{{ room.area }} м²</span>
      </div>
      <p class="room__description">{{ room.description }}</p>

      <div class="room__footer">
        <span class="room__price">
          <span class="room__from">от</span> {{ room.price_per_night.toLocaleString('ru-RU') }} ₽
          <span class="room__night">за ночь с завтраком</span>
        </span>
        <NuxtLink class="button button--soft" :to="'/rooms/' + room.slug">Выбрать <AppIcon name="arrow-right" :size="17" /></NuxtLink>
      </div>
    </div>
  </article>
</template>
`, {
      4: 'defineProps объявляет входной параметр room с типом Room.',
      5: 'Computed склоняет подпись по capacity и обновляется при смене props.',
      6: 'Из пути SVG получается AVIF; width/height уменьшают сдвиг макета, lazy откладывает загрузку.',
      11: 'Двоеточие связывает атрибут с выражением; без него :to был бы просто текстом.',
      15: 'Фигурные скобки безопасно выводят текст как текст, а не HTML.',
    }, [
      'Фрагмент содержит полный script и template карточки; стили продолжаются в исходном файле ниже.',
      'Родитель передаёт `<RoomCard :room="room" />`, а компонент не знает, откуда пришли данные.',
      'Такую карточку можно переиспользовать в любом списке номеров.',
    ], 'Компонент получает props от родителя. Это однонаправленный поток: родитель владеет массивом, карточка только отображает переданный номер.'),
    codeSlide('Страница каталога: реактивный query для `useFetch`', 'frontend/app/pages/rooms/index.vue', 1, String.raw`
<script setup lang="ts">
import type { Room } from '~/types'

const capacity = ref(0)
const maxPrice = ref(0)

const query = computed(() => ({
  ...(capacity.value ? { capacity: capacity.value } : {}),
  ...(maxPrice.value ? { max_price: maxPrice.value } : {}),
}))

const { data: rooms, status, error } = await useFetch<Room[]>('/api/rooms', { query })
const hasFilters = computed(() => capacity.value > 0 || maxPrice.value > 0)

function reset(): void {
  capacity.value = 0
  maxPrice.value = 0
}

useHead({ title: 'Номера — Kivana' })
</script>
`, {
      4: '0 означает «фильтр не выбран».',
      7: 'Spread ... добавляет поле только для активного фильтра.',
      12: 'useFetch следит за computed query и повторяет запрос при его изменении.',
      12: 'Room[] типизирует data: массив карточек, а не произвольный any.',
      15: 'reset меняет ref; остальная цепочка срабатывает реактивно.',
    }, [
      'В template `v-model.number="capacity"` связывает select с ref и преобразует значение в число.',
      'Во время SSR `await useFetch` дожидается ответа, поэтому HTML приходит с карточками.',
      'При изменении фильтра в браузере тот же composable запрашивает новые данные через proxy.',
    ], 'Это компактный пример всей Vue-реактивности: select меняет ref, computed создаёт query, useFetch загружает данные, шаблон перерисовывает список.'),
    codeSlide('Общее состояние пользователя без отдельного store', 'frontend/app/composables/useCurrentUser.ts', 1, String.raw`
import type { CurrentUser } from '~/types'

export function useCurrentUser() {
  const user = useState<CurrentUser | null>('current-user', () => null)
  const requestFetch = useRequestFetch()

  async function refresh(): Promise<void> {
    try {
      user.value = await requestFetch<CurrentUser>('/api/auth/me')
    }
    catch {
      user.value = null
    }
  }

  function clear(): void {
    user.value = null
  }

  function load(): Promise<void> {
    return callOnce('current-user', refresh)
  }

  return { user, refresh, clear, load }
}
`, {
      4: 'useState создаёт общее SSR-совместимое состояние с известным ключом.',
      6: 'useRequestFetch пробрасывает cookie входящего запроса при серверном рендере.',
      8: 'refresh получает пользователя и записывает его в общее состояние.',
      12: 'Любая ошибка /me превращается в гостя: публичный сайт продолжает работать.',
      25: 'callOnce не даёт повторно загружать пользователя при каждом переходе.',
    }, [
      'Pinia здесь не нужна: общего состояния ровно одно.',
      'После входа `user.value` обновляется сразу, после выхода вызывается clear.',
      'SSR переносит результат в браузер, поэтому шапка сразу знает роль и имя.',
    ], 'Composable — это переиспользуемая функция с состоянием и логикой Vue. Здесь она заменяет целую библиотеку управления состоянием.'),
    slide('`useFetch` и `$fetch`: чтение против действия', [
      '`useFetch` — для данных страницы: SSR, кэш, перенос payload, реактивные параметры, `status` и `error`.',
      '`$fetch` — для события: отправить форму, сменить статус, сохранить профиль.',
      'Относительный путь `/api/**` одинаково проходит через Nitro в обоих случаях.',
      'После действия код либо присваивает полный обновлённый ответ, либо вызывает `refresh()` списка.',
    ], [
      'Выбор fetch-функции зависит от момента вызова.',
      'Для отображения страницы нужен useFetch. Для нажатия кнопки — обычный асинхронный вызов доллар фетч.',
      'В карточке брони backend возвращает полный detail после действия, поэтому frontend просто заменяет объект и все связанные блоки обновляются.',
    ], { visual: 'frontend' }),
    codeSlide('Ошибки API: из `unknown` в понятный интерфейс', 'frontend/app/utils/apiError.ts', 17, String.raw`
export function apiErrorMessage(error: unknown, fallback: string): string {
  const detail = errorDetail(error)
  if (typeof detail === 'string') {
    return detail
  }
  const first = Array.isArray(detail) ? (detail[0] as ValidationIssue) : undefined
  if (typeof first?.msg === 'string' && /[а-яё]/i.test(first.msg)) {
    return cleanMessage(first.msg)
  }
  return fallback
}

export function apiFieldErrors(error: unknown): Record<string, string> {
  const detail = errorDetail(error)
  const fields: Record<string, string> = {}
  if (!Array.isArray(detail)) {
    return fields
  }
  for (const issue of detail as ValidationIssue[]) {
    const field = Array.isArray(issue.loc) ? issue.loc.at(-1) : undefined
    if (typeof field === 'string' && typeof issue.msg === 'string' && /[а-яё]/i.test(issue.msg)) {
      fields[field] = cleanMessage(issue.msg)
    }
  }
  return fields
}
`, {
      17: 'unknown заставляет явно проверять форму ошибки вместо слепого доступа к полям.',
      19: 'Строковый detail уже содержит русский текст HTTPException.',
      22: 'Pydantic 422 приходит массивом; берётся первое сообщение для общего текста.',
      30: 'Вторая функция раскладывает ошибки по именам полей.',
      37: 'loc.at(-1) извлекает последнее имя, например password из body.password.',
    }, [
      'useFetch заполняет error и обычно не бросает исключение, поэтому страницы отдельно показывают ошибку загрузки.',
      'Для $fetch используется try/catch и эта общая утилита.',
      'Встроенные английские сообщения Pydantic заменяются запасным русским fallback.',
    ], 'Общая утилита избавляет каждую форму от повторного разбора ошибок. Она отличает простую строку detail от массива ошибок валидации.'),
    shotSlide('Mobile-first: один интерфейс на разных экранах', '31-mobile-rooms', [
      'Базовые стили рассчитаны на телефон; `@media (min-width: 640px)` и `1024px` раскрывают сетку.',
      'Поля не меньше 16 px, кнопки и ссылки имеют тач-цели от 44 px.',
      '`viewport-fit=cover` и `env(safe-area-inset-*)` учитывают вырезы экрана.',
      'Нативные `type=date`, `email`, `tel`, `datetime-local` вызывают подходящие мобильные контролы.',
    ], [
      'Mobile first означает, что одноколоночный телефон является базой, а не позднейшим патчем.',
      'На планшете появляются две колонки, на десктопе — более широкие сетки и липкая форма.',
      'При этом функциональность не меняется: тот же Vue-компонент и тот же API работают на всех ширинах.',
    ]),
    shotSlide('Таблица превращается в карточки', '26-mobile-admin', [
      'На `<1024px` `table`, `tbody`, `tr`, `td` становятся блоками.',
      'Заголовок таблицы визуально скрыт, а `td[data-label]::before` выводит подпись поля.',
      'Поэтому каждая содержательная ячейка имеет `data-label`, совпадающий с `th`.',
      'Ячейка `.actions` на узком экране становится flex с переносом кнопок.',
    ], [
      'Широкую админскую таблицу нельзя просто ужать до телефона.',
      'CSS превращает каждую строку в карточку. Подписи приходят из data-label, поэтому не нужно дублировать их JavaScriptом.',
      'На десктопе остаётся обычная табличная раскладка, а ячейку действий специально не делают flex, чтобы не разорвать строку.',
    ]),
    quizSlide('Проверка: Nuxt, Vue и TypeScript', [
      { q: 'Что делает computed?', o: ['Создаёт контейнер', 'Вычисляет производное реактивное значение', 'Отправляет письмо'], a: 1, w: 'Оно пересчитывается при изменении зависимостей.' },
      { q: 'Что означает файл pages/rooms/[slug].vue?', o: ['Статический /rooms/slug', 'Динамический /rooms/:slug', 'CSS-класс'], a: 1, w: 'Квадратные скобки создают параметр маршрута.' },
      { q: 'Чем useFetch отличается от $fetch?', o: ['Первый для SSR-данных, второй для действий', 'Они всегда одинаковы', '$fetch работает только offline'], a: 0, w: 'useFetch добавляет состояние, кэш и реактивные запросы страницы.' },
      { q: 'Зачем useRequestFetch?', o: ['Для проброса cookie при SSR', 'Для хэширования', 'Для мобильного CSS'], a: 0, w: 'Иначе серверный /api/auth/me не увидел бы сессию браузера.' },
      { q: 'Откуда берётся подпись поля в мобильной таблице?', o: ['Из data-label ячейки', 'Из пароля', 'Из Docker'], a: 0, w: 'CSS content: attr(data-label).' },
    ]),
  ],
})
