<script setup lang="ts">
import type { Room } from '~/types'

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

function roomCountLabel(count: number): string {
  const lastTwo = count % 100
  const last = count % 10
  const word = lastTwo >= 11 && lastTwo <= 14 ? 'комнат' : last === 1 ? 'комната' : last >= 2 && last <= 4 ? 'комнаты' : 'комнат'
  return `${count} ${word}`
}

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
</script>

<template>
  <section v-if="room" class="room-page">
    <div class="container">
      <nav class="crumbs" aria-label="Хлебные крошки">
        <NuxtLink to="/rooms">Номера</NuxtLink><span>/</span><span>{{ room.name }}</span>
      </nav>

      <div class="room-heading">
        <div>
          <p class="eyebrow">Ваш отдых в Kivana</p>
          <h1>{{ room.name }}</h1>
        </div>
        <span class="room-heading__status" :class="{ 'room-heading__status--off': !room.is_available }">
          <span />{{ room.is_available ? 'Доступен для бронирования' : 'Временно недоступен' }}
        </span>
      </div>

      <div class="layout">
        <div class="content">
          <div class="photo-wrap">
            <img class="photo" :src="room.image.replace(/\.svg$/, '.avif')" :alt="'Интерьер номера «' + room.name + '»'" width="1600" height="1067" fetchpriority="high">
          </div>

          <div class="meta">
            <span><AppIcon name="users" :size="19" />до {{ room.capacity }} {{ room.capacity === 1 ? 'гостя' : 'гостей' }}</span>
            <span><AppIcon name="area" :size="19" />{{ room.area }} м²</span>
            <span><AppIcon name="rooms" :size="19" />{{ roomCountLabel(room.room_count) }}</span>
            <span><AppIcon name="wifi" :size="19" />Бесплатный Wi-Fi</span>
          </div>

          <div class="description">
            <p class="eyebrow">О номере</p>
            <h2>Продуманный комфорт</h2>
            <p>{{ room.description }}</p>
          </div>

          <div class="amenities-block">
            <h2>Что вас ждёт</h2>
            <ul class="amenities">
              <li v-for="item in room.amenities" :key="item">
                <span><AppIcon name="check" :size="16" /></span>{{ item }}
              </li>
            </ul>
          </div>

          <p v-if="!room.is_available" class="notice notice--error">
            Номер временно снят с продажи. Выберите другой или позвоните нам.
          </p>
        </div>

        <aside id="booking" ref="aside" class="aside">
          <div class="aside__price">
            <span>Стоимость проживания</span>
            <p>{{ room.price_per_night.toLocaleString('ru-RU') }} ₽ <small>/ ночь</small></p>
            <span class="aside__note"><AppIcon name="shield" :size="15" />Без онлайн-предоплаты</span>
          </div>

          <div v-if="!room.is_available" class="card gate">
            <span class="gate__icon"><AppIcon name="calendar" :size="25" /></span>
            <h2>Номер недоступен</h2>
            <p>Мы подберём похожий вариант на ваши даты.</p>
            <NuxtLink class="button" to="/rooms">Смотреть другие номера</NuxtLink>
          </div>

          <div v-else-if="!user" class="card gate">
            <span class="gate__icon"><AppIcon name="calendar" :size="25" /></span>
            <h2>Забронировать номер</h2>
            <p>Войдите, чтобы отправить заявку и следить за её статусом в личном кабинете.</p>
            <NuxtLink class="button" :to="{ path: '/login', query: { next: route.fullPath } }">
              Войти и забронировать <AppIcon name="arrow-right" :size="18" />
            </NuxtLink>
            <p class="gate__note">Впервые у нас? <NuxtLink to="/register">Создать аккаунт</NuxtLink></p>
            <div class="gate__secure"><AppIcon name="shield" :size="16" />Данные защищены, оплата на месте</div>
          </div>

          <div v-else-if="!user.email_verified_at" class="card gate">
            <span class="gate__icon"><AppIcon name="mail" :size="25" /></span>
            <h2>Подтвердите email</h2>
            <p>Мы отправили ссылку на {{ user.email }}. После подтверждения вы сможете бронировать номера.</p>
            <NuxtLink class="button button--ghost" to="/account">Перейти в личный кабинет</NuxtLink>
          </div>

          <BookingForm v-else :room="room" />
        </aside>
      </div>
    </div>

    <div class="cta" :class="{ 'cta--visible': showStickyCta }">
      <p class="cta__price">
        {{ room.price_per_night.toLocaleString('ru-RU') }} ₽
        <span class="cta__night">за ночь с завтраком</span>
      </p>
      <a class="button" href="#booking">Забронировать <AppIcon name="arrow-right" :size="18" /></a>
    </div>
  </section>
</template>

<style scoped>
.room-page {
  padding: 28px 0 96px;
}

.crumbs {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 9px;
  margin-bottom: 40px;
  color: var(--muted);
  font-size: 0.8rem;
}

.crumbs a {
  color: var(--accent);
}

.crumbs span:last-child {
  color: var(--text);
}

.room-heading {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: var(--space-2);
  margin-bottom: 32px;
}

.room-heading h1 {
  margin: 0;
  font-size: clamp(2.4rem, 5vw, 3.75rem);
}

.room-heading__status {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 10px;
  padding: 8px 13px;
  border: 1px solid #cee0d2;
  border-radius: 999px;
  background: #edf5ed;
  color: var(--accent-dark);
  font-size: 0.72rem;
  font-weight: 700;
}

.room-heading__status > span {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--accent);
}

.room-heading__status--off {
  border-color: #ead5ce;
  background: #f9eeea;
  color: var(--danger);
}

.room-heading__status--off > span {
  background: var(--danger);
}

.layout {
  display: grid;
  align-items: start;
  gap: 40px;
  grid-template-columns: minmax(0, 1fr);
}

.photo-wrap {
  overflow: hidden;
  border-radius: var(--radius);
}

.photo {
  width: 100%;
  height: 280px;
  object-fit: cover;
}

.meta {
  display: flex;
  flex-wrap: wrap;
  gap: 14px 24px;
  margin: 24px 0 48px;
  padding-bottom: 24px;
  border-bottom: 1px solid var(--border);
}

.meta > span {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  color: var(--muted);
  font-size: 0.84rem;
  font-weight: 600;
}

.meta .icon {
  color: var(--accent);
}

.description {
  max-width: 690px;
}

.description h2,
.amenities-block h2 {
  font-size: clamp(1.6rem, 3vw, 2rem);
}

.description > p:last-child {
  color: var(--muted);
}

.amenities-block {
  margin-top: 48px;
}

.amenities {
  display: grid;
  gap: 12px;
  margin: 0;
  padding: 0;
  list-style: none;
}

.amenities li {
  display: flex;
  align-items: center;
  gap: 11px;
  padding: 13px 15px;
  border: 1px solid var(--border);
  border-radius: 13px;
  background: var(--surface);
  color: var(--text);
  font-size: 0.85rem;
}

.amenities li > span {
  display: grid;
  width: 25px;
  height: 25px;
  place-items: center;
  border-radius: 50%;
  background: var(--accent-soft);
  color: var(--accent);
}

.aside {
  scroll-margin-top: 110px;
}

.aside__price {
  margin-bottom: 20px;
  padding: 0 4px;
}

.aside__price > span:first-child {
  color: var(--muted);
  font-size: 0.75rem;
}

.aside__price p {
  margin: 2px 0 5px;
  color: var(--heading);
  font-size: 2rem;
  font-weight: 800;
  letter-spacing: -0.05em;
}

.aside__price small {
  color: var(--muted);
  font-size: 0.8rem;
  font-weight: 500;
  letter-spacing: 0;
}

.aside__note {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  color: var(--accent);
  font-size: 0.72rem;
  font-weight: 650;
}

.gate {
  padding: 28px 24px;
}

.gate__icon {
  display: grid;
  width: 52px;
  height: 52px;
  margin-bottom: 22px;
  place-items: center;
  border-radius: 16px;
  background: var(--accent-soft);
  color: var(--accent);
}

.gate h2 {
  font-size: 1.5rem;
}

.gate > p {
  color: var(--muted);
  font-size: 0.9rem;
}

.gate > .button {
  width: 100%;
  margin-top: 8px;
}

.gate__note {
  margin: 16px 0 0;
  text-align: center;
  font-size: 0.8rem !important;
}

.gate__note a {
  font-weight: 700;
}

.gate__secure {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 7px;
  margin: 22px -4px -4px;
  padding-top: 16px;
  border-top: 1px solid var(--border);
  color: var(--muted);
  font-size: 0.7rem;
}

.cta {
  position: fixed;
  right: 0;
  bottom: 0;
  left: 0;
  z-index: 15;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-2);
  padding: 10px max(20px, var(--safe-right)) calc(10px + var(--safe-bottom)) max(20px, var(--safe-left));
  border-top: 1px solid var(--border);
  background: rgba(255, 255, 255, 0.96);
  box-shadow: 0 -8px 30px rgba(24, 61, 43, 0.09);
  backdrop-filter: blur(16px);
  transform: translateY(100%);
  visibility: hidden;
  transition: transform 0.2s ease, visibility 0.2s;
}

.cta--visible {
  transform: none;
  visibility: visible;
}

.cta__price {
  margin: 0;
  color: var(--heading);
  font-size: 1.1rem;
  font-weight: 800;
  line-height: 1.3;
}

.cta__night {
  display: block;
  color: var(--muted);
  font-size: 0.68rem;
  font-weight: 500;
}

.cta .button {
  min-height: 44px;
  padding: 10px 18px;
  font-size: 0.8rem;
}

@media (min-width: 640px) {
  .photo {
    height: 440px;
  }

  .amenities {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (min-width: 1024px) {
  .room-page {
    padding-top: 36px;
  }

  .layout {
    grid-template-columns: minmax(0, 1.55fr) minmax(330px, 0.85fr);
    gap: 64px;
  }

  .photo {
    height: 510px;
  }

  .aside {
    position: sticky;
    top: 112px;
  }

  .cta {
    display: none;
  }
}

@media (max-width: 420px) {
  .cta__night {
    display: none;
  }
}
</style>
