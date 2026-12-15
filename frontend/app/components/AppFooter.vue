<script setup lang="ts">
import type { Hotel } from '~/types'

const { data: hotel } = await useFetch<Hotel>('/api/hotel', { key: 'hotel' })
const year = new Date().getFullYear()
</script>

<template>
  <footer class="footer">
    <div class="container footer__inner">
      <div class="footer__brand">
        <NuxtLink to="/" aria-label="Kivana — на главную"><BrandLogo inverse /></NuxtLink>
        <p>Тихий отдых в историческом центре Ярославля, в двух минутах от Волги.</p>
        <span class="footer__status"><span />Стойка размещения работает круглосуточно</span>
      </div>

      <div class="footer__column">
        <p class="footer__heading">Исследовать</p>
        <nav aria-label="Меню в подвале">
          <NuxtLink to="/rooms">Номера и цены</NuxtLink>
          <NuxtLink to="/services">Услуги гостиницы</NuxtLink>
          <NuxtLink to="/contacts">Как добраться</NuxtLink>
          <NuxtLink to="/account">Личный кабинет</NuxtLink>
        </nav>
      </div>

      <div v-if="hotel" class="footer__column">
        <p class="footer__heading">Связаться</p>
        <a :href="'tel:' + hotel.phone.replace(/[^+\d]/g, '')">
          <AppIcon name="phone" :size="17" />{{ hotel.phone }}
        </a>
        <a :href="'mailto:' + hotel.email"><AppIcon name="mail" :size="17" />{{ hotel.email }}</a>
        <p class="footer__contact"><AppIcon name="pin" :size="17" />{{ hotel.address }}</p>
      </div>

      <div v-if="hotel" class="footer__column">
        <p class="footer__heading">Ваше проживание</p>
        <p class="footer__time"><span>Заезд</span><strong>с {{ hotel.check_in_time }}</strong></p>
        <p class="footer__time"><span>Выезд</span><strong>до {{ hotel.check_out_time }}</strong></p>
        <NuxtLink class="footer__booking" to="/rooms">Выбрать номер <AppIcon name="arrow-right" :size="17" /></NuxtLink>
      </div>
    </div>

    <div class="container footer__bottom">
      <span>© {{ year }} Kivana. С заботой о вашем отдыхе.</span>
      <NuxtLink to="/privacy">Политика конфиденциальности</NuxtLink>
    </div>
  </footer>
</template>

<style scoped>
.footer {
  position: relative;
  padding: 64px 0 calc(20px + var(--safe-bottom));
  overflow: hidden;
  background: var(--accent-deep);
  color: #d8e5dc;
}

.footer__inner {
  position: relative;
  z-index: 1;
  display: grid;
  gap: 40px;
}

.footer__brand > a {
  display: inline-flex;
}

.footer__brand > a:hover {
  text-decoration: none;
}

.footer__brand > p {
  max-width: 310px;
  margin: var(--space-3) 0 var(--space-2);
  color: #aec4b5;
  font-size: 0.92rem;
}

.footer__status {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  color: #c6d8cb;
  font-size: 0.75rem;
}

.footer__status > span {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--lime);
  box-shadow: 0 0 0 4px rgba(201, 230, 167, 0.1);
}

.footer__heading {
  margin-bottom: 20px;
  color: #fff;
  font-size: 0.78rem;
  font-weight: 800;
  letter-spacing: 0.11em;
  text-transform: uppercase;
}

.footer__column nav {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 11px;
}

.footer__column a,
.footer__contact {
  display: flex;
  align-items: flex-start;
  gap: 9px;
  margin-bottom: 13px;
  color: #c5d7ca;
  font-size: 0.88rem;
}

.footer__column a:hover {
  color: var(--lime);
  text-decoration: none;
}

.footer__column a .icon,
.footer__contact .icon {
  margin-top: 4px;
  color: #91b29c;
}

.footer__time {
  display: flex;
  justify-content: space-between;
  gap: var(--space-2);
  max-width: 210px;
  margin-bottom: 10px;
  color: #aec4b5;
  font-size: 0.88rem;
}

.footer__time strong {
  color: #fff;
  font-weight: 600;
}

.footer__column .footer__booking {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  min-height: var(--tap);
  margin-top: 8px;
  color: var(--lime);
  font-weight: 700;
}

.footer__bottom {
  position: relative;
  z-index: 1;
  display: flex;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 10px var(--space-3);
  margin-top: 48px;
  padding-top: 20px;
  border-top: 1px solid rgba(216, 229, 220, 0.13);
  color: #8fab99;
  font-size: 0.75rem;
}

.footer__bottom a {
  color: #b9cdbf;
}

@media (min-width: 640px) {
  .footer__inner {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (min-width: 1024px) {
  .footer {
    padding-top: 76px;
  }

  .footer__inner {
    grid-template-columns: 1.45fr 0.8fr 1.1fr 0.85fr;
    gap: 48px;
  }
}
</style>
