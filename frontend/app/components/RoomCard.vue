<script setup lang="ts">
import type { Room } from '~/types'

const props = defineProps<{ room: Room }>()
const capacityLabel = computed(() => props.room.capacity === 1 ? '1 гость' : `до ${props.room.capacity} гостей`)
const roomCountLabel = computed(() => {
  const count = props.room.room_count
  const lastTwo = count % 100
  const last = count % 10
  const word = lastTwo >= 11 && lastTwo <= 14 ? 'комнат' : last === 1 ? 'комната' : last >= 2 && last <= 4 ? 'комнаты' : 'комнат'
  return `${count} ${word}`
})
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
        <span><AppIcon name="rooms" :size="17" />{{ roomCountLabel }}</span>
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

<style scoped>
.room {
  display: flex;
  flex-direction: column;
  overflow: hidden;
  border-color: var(--border);
  box-shadow: none;
  transition: border-color 0.2s ease;
}

.room:hover {
  border-color: var(--border-strong);
}

.room__image {
  display: block;
  overflow: hidden;
}

.room__image img {
  width: 100%;
  height: 255px;
  object-fit: cover;
}

.room__body {
  display: flex;
  flex: 1;
  flex-direction: column;
  padding: 24px;
}

.room__heading {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.room__heading h3 {
  margin-bottom: 12px;
  font-size: 1.4rem;
}

.room__heading h3 a {
  color: var(--heading);
}

.room__heading h3 a:hover {
  color: var(--accent);
  text-decoration: none;
}

.room__arrow {
  display: grid;
  flex: none;
  width: 36px;
  height: 36px;
  place-items: center;
  border: 1px solid var(--border);
  border-radius: 50%;
  color: var(--accent);
  transition: background 0.2s ease, color 0.2s ease;
}

.room__arrow:hover {
  background: var(--accent);
  color: #fff;
  text-decoration: none;
}

.room__meta {
  display: flex;
  flex-wrap: wrap;
  gap: 10px 18px;
  margin-bottom: 14px;
  color: var(--muted);
  font-size: 0.8rem;
}

.room__meta span {
  display: inline-flex;
  align-items: center;
  gap: 6px;
}

.room__meta .icon {
  color: var(--accent);
}

.room__description {
  display: -webkit-box;
  margin-bottom: var(--space-3);
  overflow: hidden;
  color: var(--muted);
  font-size: 0.88rem;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 3;
}

.room__footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: var(--space-2);
  margin-top: auto;
  padding-top: 20px;
  border-top: 1px solid var(--border);
}

.room__price {
  color: var(--heading);
  font-size: 1.2rem;
  font-weight: 800;
  letter-spacing: -0.035em;
  line-height: 1.3;
}

.room__from {
  color: var(--muted);
  font-size: 0.8rem;
  font-weight: 500;
  letter-spacing: 0;
}

.room__night {
  display: block;
  color: var(--muted);
  font-size: 0.68rem;
  font-weight: 500;
  letter-spacing: 0;
}

.room__footer .button {
  min-height: 42px;
  padding: 9px 16px;
  font-size: 0.8rem;
}
</style>
