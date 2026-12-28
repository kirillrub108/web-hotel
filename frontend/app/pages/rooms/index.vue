<script setup lang="ts">
import type { Room } from '~/types'

const capacity = ref(0)
const roomCount = ref(0)
const maxPrice = ref(0)

const query = computed(() => ({
  ...(capacity.value ? { capacity: capacity.value } : {}),
  ...(roomCount.value ? { room_count: roomCount.value } : {}),
  ...(maxPrice.value ? { max_price: maxPrice.value } : {}),
}))

const { data: rooms, status, error } = await useFetch<Room[]>('/api/rooms', { query })
const hasFilters = computed(() => capacity.value > 0 || roomCount.value > 0 || maxPrice.value > 0)

function reset(): void {
  capacity.value = 0
  roomCount.value = 0
  maxPrice.value = 0
}

useHead({ title: 'Номера — Kivana' })
</script>

<template>
  <div>
    <section class="rooms-hero">
      <div class="container rooms-hero__inner">
        <div>
          <p class="eyebrow">Пространство для вашего отдыха</p>
          <h1>Найдите свой<br>идеальный номер</h1>
        </div>
        <p>
          Шесть категорий — от компактного эконома до двухуровневых апартаментов.
          Все цены включают завтрак, а бронирование не требует онлайн-оплаты.
        </p>
      </div>
    </section>

    <section class="catalog">
      <div class="container">
        <form class="filters card" @submit.prevent>
          <div class="filters__title">
            <span><AppIcon name="sparkles" :size="21" /></span>
            <div><strong>Подобрать номер</strong><small>Результаты обновятся автоматически</small></div>
          </div>
          <div class="field">
            <label for="capacity">Количество гостей</label>
            <select id="capacity" v-model.number="capacity">
              <option :value="0">Любое количество</option>
              <option :value="1">От 1 гостя</option>
              <option :value="2">От 2 гостей</option>
              <option :value="3">От 3 гостей</option>
              <option :value="4">От 4 гостей</option>
              <option :value="5">От 5 гостей</option>
            </select>
          </div>

          <div class="field">
            <label for="room_count">Количество комнат</label>
            <select id="room_count" v-model.number="roomCount">
              <option :value="0">Любое количество</option>
              <option :value="1">1 комната</option>
              <option :value="2">2 комнаты</option>
              <option :value="3">3 комнаты</option>
            </select>
          </div>

          <div class="field">
            <label for="max_price">Бюджет за ночь</label>
            <select id="max_price" v-model.number="maxPrice">
              <option :value="0">Любая цена</option>
              <option :value="3000">До 3 000 ₽</option>
              <option :value="5000">До 5 000 ₽</option>
              <option :value="7000">До 7 000 ₽</option>
              <option :value="10000">До 10 000 ₽</option>
              <option :value="15000">До 15 000 ₽</option>
            </select>
          </div>

          <button v-if="hasFilters" class="button button--ghost filters__reset" type="button" @click="reset">
            Сбросить
          </button>
        </form>

        <div class="catalog__summary">
          <p v-if="rooms && status !== 'pending'">Найдено <strong>{{ rooms.length }}</strong> {{ rooms.length === 1 ? 'вариант' : rooms.length >= 2 && rooms.length <= 4 ? 'варианта' : 'вариантов' }}</p>
          <span><AppIcon name="check" :size="16" />Завтрак и Wi-Fi уже включены</span>
        </div>

        <p v-if="status === 'pending'" class="hint"><span class="hint__dot" />Подбираем подходящие номера…</p>

        <p v-else-if="error" class="notice notice--error">
          Не удалось загрузить номера. Обновите страницу через минуту или позвоните нам.
        </p>

        <div v-else-if="rooms && rooms.length" class="grid">
          <RoomCard v-for="room in rooms" :key="room.id" :room="room" />
        </div>

        <div v-else class="card empty">
          <span class="empty__icon"><AppIcon name="leaf" :size="30" /></span>
          <h2>Ничего не найдено</h2>
          <p>Попробуйте изменить число гостей, комнат или бюджет — мы подберём другой вариант.</p>
          <button class="button" type="button" @click="reset">Показать все номера</button>
        </div>
      </div>
    </section>
  </div>
</template>

<style scoped>
.rooms-hero {
  padding: 48px 0 64px;
  border-bottom: 1px solid var(--border);
  background: #fff;
}

.rooms-hero__inner {
  display: grid;
  gap: var(--space-3);
}

.rooms-hero h1 {
  margin: 0;
  font-size: clamp(2.4rem, 5vw, 3.75rem);
}

.rooms-hero__inner > p {
  max-width: 460px;
  margin: 0;
  color: var(--muted);
}

.catalog {
  padding: 40px 0 88px;
}

.filters {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
  padding: var(--space-3);
  box-shadow: none;
}

.filters__title {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 4px;
}

.filters__title > span {
  display: grid;
  width: 44px;
  height: 44px;
  place-items: center;
  border-radius: 14px;
  background: var(--accent-soft);
  color: var(--accent);
}

.filters__title strong,
.filters__title small {
  display: block;
}

.filters__title strong {
  color: var(--heading);
  font-size: 0.95rem;
}

.filters__title small {
  margin-top: 2px;
  color: var(--muted);
  font-size: 0.7rem;
}

.filters .field {
  flex: 1;
}

.filters select {
  min-width: 190px;
  cursor: pointer;
}

.filters__reset {
  min-height: 50px;
  border-radius: var(--radius-sm);
}

.catalog__summary {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 8px var(--space-2);
  margin: 32px 0 var(--space-3);
}

.catalog__summary p {
  margin: 0;
  color: var(--muted);
  font-size: 0.9rem;
}

.catalog__summary strong {
  color: var(--heading);
}

.catalog__summary > span {
  display: flex;
  align-items: center;
  gap: 7px;
  color: var(--accent-dark);
  font-size: 0.75rem;
  font-weight: 600;
}

.hint {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  padding: 64px 0;
  color: var(--muted);
}

.hint__dot {
  width: 9px;
  height: 9px;
  border-radius: 50%;
  background: var(--accent);
  animation: pulse 1s infinite alternate;
}

.empty {
  padding: 64px 24px;
}

.empty__icon {
  display: grid;
  width: 64px;
  height: 64px;
  margin: 0 auto var(--space-3);
  place-items: center;
  border-radius: 50%;
  background: var(--accent-soft);
  color: var(--accent);
}

.empty h2 {
  font-size: 1.7rem;
}

.empty p {
  max-width: 48ch;
  margin: 0 auto var(--space-3);
}

@keyframes pulse {
  to { opacity: 0.35; }
}

@media (min-width: 760px) {
  .rooms-hero {
    padding-top: 64px;
  }

  .rooms-hero__inner {
    grid-template-columns: 1.2fr 0.8fr;
    align-items: end;
  }

  .rooms-hero__inner > p {
    padding-bottom: 8px;
  }

  .filters {
    align-items: end;
    flex-direction: row;
    flex-wrap: wrap;
    padding: 24px;
  }

  .filters__title {
    width: 100%;
    margin-bottom: 4px;
  }
}

@media (min-width: 1100px) {
  .filters {
    gap: 22px;
    padding: 26px 28px;
  }

  .filters__title {
    width: auto;
    min-width: 235px;
    margin: 0 10px 0 0;
  }
}
</style>
