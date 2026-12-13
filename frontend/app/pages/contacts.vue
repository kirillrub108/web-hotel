<script setup lang="ts">
import type { Hotel } from '~/types'

const { data: hotel } = await useFetch<Hotel>('/api/hotel', { key: 'hotel' })
useHead({ title: 'Контакты — Kivana' })
</script>

<template>
  <div>
    <section class="contacts-hero">
      <div class="container">
        <p class="eyebrow">Мы всегда на связи</p>
        <h1>Будем рады<br>вас видеть</h1>
        <p class="section__lead">Позвоните или напишите нам. Стойка размещения работает круглосуточно, а на письма мы отвечаем в рабочие часы.</p>
      </div>
    </section>

    <section class="contacts-content">
      <div class="container">
        <p v-if="!hotel" class="notice notice--error">Не удалось загрузить контакты. Обновите страницу через минуту.</p>

        <template v-else>
          <div class="layout">
            <div class="map-card">
              <img src="/images/map-yaroslavl.svg" alt="Kivana на Волжской набережной в Ярославле" width="1200" height="700">
              <div class="map-card__caption"><span><AppIcon name="pin" :size="20" /></span><div><strong>Kivana</strong><small>{{ hotel.address }}</small></div></div>
            </div>

            <div class="contact-panel">
              <p class="eyebrow">Связаться с нами</p>
              <h2>Есть вопросы?<br>Мы поможем</h2>
              <div class="contact-links">
                <a :href="'tel:' + hotel.phone.replace(/[^+\d]/g, '')">
                  <span><AppIcon name="phone" :size="22" /></span>
                  <span><small>Позвонить</small><strong>{{ hotel.phone }}</strong></span>
                  <AppIcon name="arrow-up-right" :size="18" />
                </a>
                <a :href="'mailto:' + hotel.email">
                  <span><AppIcon name="mail" :size="22" /></span>
                  <span><small>Написать</small><strong>{{ hotel.email }}</strong></span>
                  <AppIcon name="arrow-up-right" :size="18" />
                </a>
              </div>
              <div class="contact-panel__hours">
                <AppIcon name="clock" :size="20" />
                <p><strong>Ресепшен 24/7</strong><span>Всегда готовы помочь, где бы вы ни были</span></p>
              </div>
            </div>
          </div>

          <div class="info-grid">
            <article class="info-card">
              <span class="info-card__icon"><AppIcon name="calendar" :size="24" /></span>
              <h2>Заезд и выезд</h2>
              <div class="times"><p><span>Заезд</span><strong>с {{ hotel.check_in_time }}</strong></p><p><span>Выезд</span><strong>до {{ hotel.check_out_time }}</strong></p></div>
              <p class="note">Ранний заезд и поздний выезд возможны по договорённости, если номер свободен. Укажите пожелание в комментарии к заявке.</p>
            </article>

            <article class="info-card">
              <span class="info-card__icon"><AppIcon name="car" :size="24" /></span>
              <h2>Как добраться</h2>
              <p>От железнодорожного вокзала — троллейбус до остановки «Красная площадь», затем пять минут пешком вдоль набережной.</p>
              <p>На машине заезжайте со стороны Волжской набережной. Ворота во двор открывает администратор, парковка для гостей бесплатная.</p>
            </article>
          </div>

          <div class="contacts-cta">
            <div><AppIcon name="leaf" :size="28" /><p><strong>Всё готово для вашего отдыха</strong><span>Осталось выбрать даты и идеальный номер.</span></p></div>
            <NuxtLink class="button" to="/rooms">Выбрать номер <AppIcon name="arrow-right" :size="18" /></NuxtLink>
          </div>
        </template>
      </div>
    </section>
  </div>
</template>

<style scoped>
.contacts-hero {
  padding: 48px 0 64px;
  border-bottom: 1px solid var(--border);
  background: #fff;
}

.contacts-hero h1 {
  margin-bottom: var(--space-3);
  font-size: clamp(2.4rem, 5vw, 3.75rem);
}

.contacts-hero .section__lead {
  margin: 0;
}

.contacts-content {
  padding-bottom: 88px;
}

.layout {
  display: grid;
  gap: var(--space-3);
  padding-top: 48px;
}

.map-card {
  position: relative;
  min-width: 0;
  overflow: hidden;
  border: 1px solid var(--border);
  border-radius: var(--radius);
  background: var(--surface-warm);
}

.map-card > img {
  width: 100%;
  height: 360px;
  object-fit: cover;
}

.map-card__caption {
  position: absolute;
  bottom: 20px;
  left: 20px;
  display: flex;
  align-items: center;
  gap: 11px;
  max-width: calc(100% - 40px);
  padding: 12px 16px;
  border-radius: 16px;
  background: rgba(255, 255, 255, 0.94);
  box-shadow: var(--shadow);
  backdrop-filter: blur(10px);
}

.map-card__caption > span {
  display: grid;
  flex: none;
  width: 40px;
  height: 40px;
  place-items: center;
  border-radius: 12px;
  background: var(--accent-soft);
  color: var(--accent);
}

.map-card__caption strong,
.map-card__caption small {
  display: block;
}

.map-card__caption strong {
  color: var(--heading);
}

.map-card__caption small {
  color: var(--muted);
  font-size: 0.68rem;
}

.contact-panel {
  padding: 36px 28px;
  border-radius: var(--radius);
  background: var(--accent-deep);
  color: #c4d7c9;
}

.contact-panel .eyebrow {
  color: var(--lime);
}

.contact-panel h2 {
  margin-bottom: 28px;
  color: #fff;
  font-size: 2rem;
}

.contact-links {
  display: grid;
  gap: 10px;
}

.contact-links > a {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 14px 0;
  border-bottom: 1px solid rgba(255, 255, 255, 0.12);
  color: #fff;
}

.contact-links > a:hover {
  color: var(--lime);
  text-decoration: none;
}

.contact-links > a > span:first-child {
  display: grid;
  flex: none;
  width: 44px;
  height: 44px;
  place-items: center;
  border-radius: 14px;
  background: rgba(255, 255, 255, 0.09);
  color: var(--lime);
}

.contact-links > a > span:nth-child(2) {
  display: flex;
  min-width: 0;
  flex: 1;
  flex-direction: column;
}

.contact-links small {
  color: #9fb8a7;
  font-size: 0.68rem;
}

.contact-links strong {
  overflow-wrap: anywhere;
  font-size: 0.88rem;
  font-weight: 650;
}

.contact-panel__hours {
  display: flex;
  align-items: flex-start;
  gap: 11px;
  margin-top: 26px;
  color: var(--lime);
}

.contact-panel__hours .icon {
  margin-top: 2px;
}

.contact-panel__hours p {
  margin: 0;
}

.contact-panel__hours strong,
.contact-panel__hours span {
  display: block;
}

.contact-panel__hours strong {
  color: #fff;
  font-size: 0.85rem;
}

.contact-panel__hours span {
  margin-top: 3px;
  color: #9fb8a7;
  font-size: 0.7rem;
}

.info-grid {
  display: grid;
  gap: var(--space-3);
  margin-top: 56px;
}

.info-card {
  padding: 30px;
  border: 1px solid var(--border);
  border-radius: var(--radius);
  background: var(--surface);
}

.info-card__icon {
  display: grid;
  width: 50px;
  height: 50px;
  margin-bottom: 24px;
  place-items: center;
  border-radius: 16px;
  background: var(--accent-soft);
  color: var(--accent);
}

.info-card h2 {
  font-size: 1.5rem;
}

.info-card > p {
  color: var(--muted);
  font-size: 0.86rem;
}

.times {
  display: flex;
  flex-wrap: wrap;
  gap: 24px 48px;
  margin-bottom: 24px;
  padding: 20px 0;
  border-top: 1px solid var(--border);
  border-bottom: 1px solid var(--border);
}

.times p {
  display: flex;
  flex-direction: column;
  margin: 0;
}

.times span {
  color: var(--muted);
  font-size: 0.72rem;
}

.times strong {
  color: var(--accent);
  font-size: 1.4rem;
}

.info-card .note {
  margin: 0;
  font-size: 0.8rem;
}

.contacts-cta {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: var(--space-3);
  margin-top: 56px;
  padding: 28px;
  border-radius: var(--radius);
  background: var(--accent-soft);
}

.contacts-cta > div {
  display: flex;
  align-items: center;
  gap: 14px;
  color: var(--accent);
}

.contacts-cta p {
  margin: 0;
}

.contacts-cta strong,
.contacts-cta span {
  display: block;
}

.contacts-cta strong {
  color: var(--heading);
}

.contacts-cta span {
  margin-top: 2px;
  color: var(--muted);
  font-size: 0.8rem;
}

@media (min-width: 800px) {
  .contacts-hero {
    padding-top: 64px;
  }

  .layout {
    grid-template-columns: minmax(0, 1.35fr) minmax(310px, 0.8fr);
  }

  .map-card > img {
    height: 100%;
    min-height: 500px;
  }

  .contact-panel {
    padding: 42px 34px;
  }

  .info-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}
</style>
