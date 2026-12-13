<script setup lang="ts">
import type { Hotel, Room, Service } from '~/types'

const { data: hotel } = await useFetch<Hotel>('/api/hotel', { key: 'hotel' })
const { data: rooms, error: roomsError } = await useFetch<Room[]>('/api/rooms', { key: 'rooms-all' })

const popular = computed(() => (rooms.value ?? []).slice(0, 3))
const { data: services } = await useFetch<Service[]>('/api/services', { key: 'services' })
const featured = computed(() =>
  groupServices(services.value ?? []).map(group => group.services[0]).filter((service): service is Service => service !== undefined),
)

useHead({ title: 'Kivana — гостиница в Ярославле' })
</script>

<template>
  <div class="home">
    <section class="hero">
      <div class="container hero__grid">
        <div class="hero__content">
          <p class="eyebrow">Бутик-гостиница в центре Ярославля</p>
          <h1>Тихая гавань<br><span>в сердце города</span></h1>
          <p class="hero__tagline">
            Исторический особняк, внимательный сервис и прогулки по Волжской набережной — всё начинается здесь.
          </p>
          <div class="hero__actions">
            <NuxtLink class="button" to="/rooms">Выбрать номер <AppIcon name="arrow-right" :size="19" /></NuxtLink>
            <NuxtLink class="hero__link" to="/contacts">Как нас найти <AppIcon name="arrow-up-right" :size="18" /></NuxtLink>
          </div>
          <ul class="hero__benefits">
            <li><AppIcon name="check" :size="17" />Завтрак до полудня</li>
            <li><AppIcon name="check" :size="17" />Без онлайн-предоплаты</li>
          </ul>
        </div>

        <div class="hero__visual">
          <img src="/images/hotel-hero.avif" alt="Светлое лобби гостиницы с зелёными растениями" width="1600" height="1067" fetchpriority="high">
        </div>
      </div>

      <div v-if="hotel" class="container hero__details">
        <div><AppIcon name="calendar" :size="22" /><span>Заезд<strong>с {{ hotel.check_in_time }}</strong></span></div>
        <div><AppIcon name="clock" :size="22" /><span>Выезд<strong>до {{ hotel.check_out_time }}</strong></span></div>
        <div><AppIcon name="heart" :size="22" /><span>Всегда рядом<strong>Ресепшен 24/7</strong></span></div>
        <div><AppIcon name="coffee" :size="22" /><span>Включено<strong>Завтрак и Wi-Fi</strong></span></div>
      </div>
    </section>

    <section class="section about-section">
      <div class="container about">
        <div class="about__visual">
          <img src="/images/hotel-about.avif" alt="Светлый интерьер гостиницы с зелёными растениями" width="1600" height="1066" loading="lazy">
        </div>
        <div class="about__content">
          <p class="eyebrow">Место с историей</p>
          <h2>Почувствуйте себя<br>как дома</h2>
          <p class="about__description">{{ hotel?.description }}</p>
          <ul v-if="hotel" class="about__facts">
            <li><strong>18</strong><span>уютных номеров</span></li>
            <li><strong>2 мин</strong><span>до набережной</span></li>
            <li><strong>{{ hotel.check_in_time }}</strong><span>время заезда</span></li>
            <li><strong>24/7</strong><span>на связи с вами</span></li>
          </ul>
          <NuxtLink class="about__link" to="/contacts">Узнать больше о гостинице <AppIcon name="arrow-right" :size="18" /></NuxtLink>
        </div>
      </div>
    </section>

    <section class="section section--warm rooms-section">
      <div class="container">
        <div class="section-heading">
          <div class="section-heading__copy">
            <p class="eyebrow">Ваше пространство</p>
            <h2>Номера для любого путешествия</h2>
            <p>От компактной комнаты для деловой поездки до просторных апартаментов для всей семьи.</p>
          </div>
          <NuxtLink class="button button--ghost section-heading__link" to="/rooms">Все номера <AppIcon name="arrow-right" :size="18" /></NuxtLink>
        </div>
        <p v-if="roomsError" class="notice notice--error">Не удалось загрузить номера. Обновите страницу через минуту.</p>
        <div v-else class="grid">
          <RoomCard v-for="room in popular" :key="room.id" :room="room" />
        </div>
      </div>
    </section>

    <section v-if="featured.length" class="section services-section">
      <div class="container">
        <div class="section-heading">
          <div class="section-heading__copy">
            <p class="eyebrow">Больше, чем просто ночлег</p>
            <h2>Забота в каждой детали</h2>
            <p>Добавьте услуги к подтверждённой брони в личном кабинете. Оплата — на ресепшене.</p>
          </div>
        </div>
        <div class="services-grid">
          <article v-for="service in featured" :key="service.id" class="service">
            <span class="service__icon">
              <AppIcon
                :name="service.category === 'food' ? 'coffee' : service.category === 'transfer' ? 'car' : service.category === 'wellness' ? 'wellness' : service.category === 'housekeeping' ? 'sparkles' : 'leaf'"
                :size="25"
              />
            </span>
            <h3>{{ service.title }}</h3>
            <p>{{ service.description }}</p>
            <span class="service__price">{{ servicePriceLabel(service) }}</span>
          </article>
        </div>
        <NuxtLink class="services-section__link" to="/services">Посмотреть все услуги <AppIcon name="arrow-up-right" :size="18" /></NuxtLink>
      </div>
    </section>

    <section v-if="hotel" class="home-cta-section">
      <div class="container">
        <div class="home-cta">
          <div class="home-cta__copy">
            <p class="eyebrow">Ваш отдых начинается здесь</p>
            <h2>Пора выдохнуть<br>и насладиться моментом</h2>
            <p>Выберите даты онлайн или позвоните нам — поможем с идеальным номером.</p>
          </div>
          <div class="home-cta__actions">
            <NuxtLink class="button button--light" to="/rooms">Забронировать номер <AppIcon name="arrow-right" :size="18" /></NuxtLink>
            <a :href="'tel:' + hotel.phone.replace(/[^+\d]/g, '')"><AppIcon name="phone" :size="18" />{{ hotel.phone }}</a>
          </div>
        </div>
      </div>
    </section>
  </div>
</template>

<style scoped>
.hero {
  padding: 48px 0 0;
  background: #fff;
}

.hero__grid {
  position: relative;
  display: grid;
  align-items: center;
  gap: 48px;
}

.hero__content {
  position: relative;
  z-index: 2;
}

.hero h1 {
  max-width: 680px;
  margin-bottom: var(--space-3);
  font-size: clamp(2.6rem, 6vw, 4.75rem);
  letter-spacing: -0.055em;
  line-height: 1.06;
}

.hero h1 span {
  color: var(--accent);
}

.hero__tagline {
  max-width: 520px;
  color: var(--muted);
  font-size: clamp(1rem, 2vw, 1.14rem);
}

.hero__actions {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 16px var(--space-3);
  margin-top: 32px;
}

.hero__link {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  min-height: var(--tap);
  color: var(--heading);
  font-weight: 700;
}

.hero__link:hover {
  color: var(--accent);
  text-decoration: none;
}

.hero__benefits {
  display: flex;
  flex-wrap: wrap;
  gap: 10px var(--space-3);
  margin: 28px 0 0;
  padding: 0;
  color: var(--muted);
  font-size: 0.8rem;
  list-style: none;
}

.hero__benefits li {
  display: flex;
  align-items: center;
  gap: 7px;
}

.hero__benefits .icon {
  color: var(--accent);
}

.hero__visual {
  width: 100%;
  max-width: 640px;
  margin: 0 auto;
}

.hero__visual img {
  width: 100%;
  height: 340px;
  border-radius: var(--radius-lg);
  object-fit: cover;
}

.hero__details {
  position: relative;
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 22px 16px;
  margin-top: 56px;
  padding-top: 28px;
  padding-bottom: 28px;
  border-top: 1px solid rgba(40, 117, 83, 0.13);
}

.hero__details > div {
  display: flex;
  align-items: center;
  gap: 12px;
}

.hero__details .icon {
  color: var(--accent);
}

.hero__details span {
  display: flex;
  flex-direction: column;
  color: var(--muted);
  font-size: 0.7rem;
}

.hero__details strong {
  color: var(--heading);
  font-size: 0.86rem;
  font-weight: 700;
}

.about {
  display: grid;
  align-items: center;
  gap: 48px;
}

.about__visual {
  max-width: 560px;
}

.about__visual > img {
  width: 100%;
  height: 360px;
  border-radius: var(--radius-lg);
  object-fit: cover;
}

.about__description {
  display: -webkit-box;
  overflow: hidden;
  color: var(--muted);
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 7;
}

.about__facts {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 24px;
  margin: 32px 0;
  padding: 28px 0;
  border-top: 1px solid var(--border);
  border-bottom: 1px solid var(--border);
  list-style: none;
}

.about__facts li {
  display: flex;
  flex-direction: column;
}

.about__facts strong {
  color: var(--accent);
  font-size: 1.65rem;
  letter-spacing: -0.04em;
}

.about__facts span {
  color: var(--muted);
  font-size: 0.78rem;
}

.about__link,
.services-section__link {
  display: inline-flex;
  align-items: center;
  gap: 9px;
  min-height: var(--tap);
  color: var(--accent-dark);
  font-weight: 750;
}

.about__link:hover,
.services-section__link:hover {
  color: var(--accent);
  text-decoration: none;
}

.rooms-section {
  border-top: 1px solid rgba(210, 224, 212, 0.6);
  border-bottom: 1px solid rgba(210, 224, 212, 0.6);
}

.services-grid {
  display: grid;
  gap: var(--space-2);
}

.service {
  padding: 28px 24px;
  border: 1px solid var(--border);
  border-radius: var(--radius);
  background: var(--surface);
  transition: border-color 0.2s ease;
}

.service:hover {
  border-color: var(--border-strong);
}

.service__icon {
  display: grid;
  width: 50px;
  height: 50px;
  margin-bottom: var(--space-3);
  place-items: center;
  border-radius: 16px;
  background: var(--accent-soft);
  color: var(--accent);
}

.service h3 {
  font-size: 1.08rem;
}

.service p {
  display: -webkit-box;
  margin-bottom: var(--space-2);
  overflow: hidden;
  color: var(--muted);
  font-size: 0.87rem;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 3;
}

.service__price {
  color: var(--accent-dark);
  font-size: 0.85rem;
  font-weight: 750;
}

.services-section__link {
  margin-top: var(--space-3);
}

.home-cta-section {
  padding: 0 0 72px;
}

.home-cta {
  display: grid;
  align-items: center;
  gap: var(--space-3);
  padding: 40px 28px;
  border-radius: var(--radius-lg);
  background: var(--accent-deep);
  color: #d4e3d8;
}

.home-cta .eyebrow {
  color: var(--lime);
}

.home-cta h2 {
  color: #fff;
}

.home-cta__copy > p:last-child {
  max-width: 500px;
  margin: 0;
  color: #b6cbbd;
  font-size: 0.94rem;
}

.home-cta__actions {
  display: flex;
  align-items: flex-start;
  flex-direction: column;
  gap: var(--space-2);
}

.home-cta__actions > a:last-child {
  display: inline-flex;
  align-items: center;
  gap: 9px;
  min-height: var(--tap);
  color: #fff;
  font-weight: 700;
}

@media (min-width: 640px) {
  .hero {
    padding-top: 64px;
  }

  .hero__visual img {
    height: 440px;
  }

  .hero__details {
    grid-template-columns: repeat(4, minmax(0, 1fr));
  }

  .services-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .home-cta {
    padding: 48px;
  }
}

@media (min-width: 1024px) {
  .hero__grid {
    grid-template-columns: minmax(0, 1fr) minmax(440px, 0.95fr);
    gap: 64px;
  }

  .hero__visual {
    max-width: none;
  }

  .hero__visual img {
    height: 500px;
  }

  .hero__details {
    margin-top: 48px;
  }

  .hero__details > div {
    justify-content: center;
    border-right: 1px solid rgba(40, 117, 83, 0.13);
  }

  .hero__details > div:first-child {
    justify-content: flex-start;
  }

  .hero__details > div:last-child {
    border: 0;
  }

  .about {
    grid-template-columns: minmax(360px, 0.9fr) minmax(0, 1.1fr);
    gap: 80px;
  }

  .about__visual {
    max-width: none;
  }

  .about__visual > img {
    height: 460px;
  }

  .services-grid {
    grid-template-columns: repeat(5, minmax(0, 1fr));
  }

  .service {
    padding: 26px 20px;
  }

  .home-cta {
    grid-template-columns: 1.5fr 1fr;
    padding: 56px 64px;
  }

  .home-cta__actions {
    align-items: flex-end;
    justify-content: center;
  }
}

@media (max-width: 420px) {
  .hero__actions .button {
    width: 100%;
  }
}
</style>
