<script setup lang="ts">
import type { Service } from '~/types'

const { data: services, error } = await useFetch<Service[]>('/api/services', { key: 'services' })
const groups = computed(() => groupServices(services.value ?? []))

useHead({
  title: 'Услуги — Kivana',
  meta: [{ name: 'description', content: 'Услуги гостиницы Kivana: еда в номер, уборка, трансфер, SPA.' }],
})
</script>

<template>
  <div>
    <section class="services-hero">
      <div class="container services-hero__inner">
        <div>
          <p class="eyebrow">Всё для вашего комфорта</p>
          <h1>Забота,<br>которую чувствуешь</h1>
          <p>От любимого завтрака в постель до расслабляющего SPA — добавьте к проживанию то, что сделает его особенным.</p>
        </div>
      </div>
    </section>

    <section class="section services-catalog">
      <div class="container">
        <p v-if="error" class="notice notice--error">Не удалось загрузить услуги. Обновите страницу через минуту.</p>

        <template v-else-if="groups.length">
          <div v-for="group in groups" :key="group.category" class="group">
            <div class="group__heading">
              <h2>{{ group.title }}</h2>
              <span>{{ group.services.length }}</span>
            </div>
            <div class="grid">
              <article v-for="service in group.services" :key="service.id" class="service">
                <div class="service__top">
                  <span class="service__icon">
                    <AppIcon
                      :name="service.category === 'food' ? 'coffee' : service.category === 'transfer' ? 'car' : service.category === 'wellness' ? 'wellness' : service.category === 'housekeeping' ? 'sparkles' : 'leaf'"
                      :size="24"
                    />
                  </span>
                  <span class="service__price">{{ servicePriceLabel(service) }}</span>
                </div>
                <h3>{{ service.title }}</h3>
                <p class="service__text">{{ service.description }}</p>
                <span class="service__available"><AppIcon name="check" :size="14" />Можно заказать к проживанию</span>
              </article>
            </div>
          </div>
        </template>

        <p v-else class="muted">Каталог услуг пока пуст.</p>

        <div class="order-info">
          <div class="order-info__heading">
            <p class="eyebrow">Просто и удобно</p>
            <h2>Как заказать услугу</h2>
            <p>Услуги доступны к подтверждённой брони. Оплата — на ресепшене.</p>
          </div>
          <ol class="order-info__steps">
            <li><span>01</span><div><strong>Выберите номер</strong><p>Забронируйте проживание на нужные даты.</p></div></li>
            <li><span>02</span><div><strong>Откройте свою бронь</strong><p>В личном кабинете появится каталог услуг.</p></div></li>
            <li><span>03</span><div><strong>Наслаждайтесь отдыхом</strong><p>Мы всё подготовим к выбранному времени.</p></div></li>
          </ol>
          <NuxtLink class="button" to="/rooms">Выбрать номер <AppIcon name="arrow-right" :size="18" /></NuxtLink>
        </div>
      </div>
    </section>
  </div>
</template>

<style scoped>
.services-hero {
  padding: 48px 0 64px;
  border-bottom: 1px solid var(--border);
  background: #fff;
}

.services-hero h1 {
  margin-bottom: var(--space-3);
  font-size: clamp(2.4rem, 5vw, 3.75rem);
}

.services-hero__inner > div > p:last-child {
  max-width: 580px;
  margin: 0;
  color: var(--muted);
}

.services-catalog {
  padding-top: 72px;
}

.group {
  margin-bottom: 64px;
}

.group__heading {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: var(--space-3);
}

.group__heading h2 {
  margin: 0;
  font-size: clamp(1.55rem, 3vw, 2rem);
}

.group__heading > span {
  display: grid;
  width: 28px;
  height: 28px;
  place-items: center;
  border-radius: 50%;
  background: var(--accent-soft);
  color: var(--accent);
  font-size: 0.75rem;
  font-weight: 800;
}

.service {
  display: flex;
  flex-direction: column;
  padding: 26px;
  border: 1px solid var(--border);
  border-radius: var(--radius);
  background: var(--surface);
  transition: border-color 0.2s ease;
}

.service:hover {
  border-color: var(--border-strong);
}

.service__top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 12px;
  margin-bottom: var(--space-3);
}

.service__icon {
  display: grid;
  width: 48px;
  height: 48px;
  place-items: center;
  border-radius: 15px;
  background: var(--accent-soft);
  color: var(--accent);
}

.service__price {
  color: var(--accent-dark);
  font-size: 0.85rem;
  font-weight: 800;
}

.service h3 {
  font-size: 1.1rem;
}

.service__text {
  color: var(--muted);
  font-size: 0.86rem;
}

.service__available {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  margin-top: auto;
  padding-top: 10px;
  color: var(--accent);
  font-size: 0.7rem;
  font-weight: 650;
}

.order-info {
  display: grid;
  gap: var(--space-3);
  margin-top: 88px;
  padding: 36px 28px;
  border-radius: var(--radius-lg);
  background: var(--accent-deep);
  color: #c3d5c7;
}

.order-info .eyebrow {
  color: var(--lime);
}

.order-info h2 {
  color: #fff;
}

.order-info__heading > p:last-child {
  margin: 0;
  color: #adc5b4;
  font-size: 0.9rem;
}

.order-info__steps {
  display: grid;
  gap: var(--space-3);
  margin: 0;
  padding: 0;
  list-style: none;
}

.order-info__steps li {
  display: flex;
  align-items: flex-start;
  gap: 14px;
}

.order-info__steps li > span {
  color: var(--lime);
  font-size: 0.75rem;
  font-weight: 800;
  letter-spacing: 0.05em;
}

.order-info__steps strong {
  color: #fff;
  font-size: 0.9rem;
}

.order-info__steps p {
  margin: 3px 0 0;
  color: #a9c1b0;
  font-size: 0.78rem;
}

.order-info > .button {
  justify-self: start;
  border-color: var(--lime);
  background: var(--lime);
  color: var(--accent-deep);
}

@media (min-width: 700px) {
  .order-info {
    padding: 48px;
  }
}

@media (min-width: 1024px) {
  .order-info {
    grid-template-columns: 1fr 1.5fr;
    align-items: center;
    padding: 56px;
  }

  .order-info__steps {
    grid-row: span 2;
  }

  .order-info > .button {
    align-self: start;
  }
}
</style>
