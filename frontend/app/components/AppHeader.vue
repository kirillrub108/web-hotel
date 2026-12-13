<script setup lang="ts">
const isMenuOpen = ref(false)
const { user } = useCurrentUser()
const route = useRoute()

watch(() => route.fullPath, () => {
  isMenuOpen.value = false
})
</script>

<template>
  <header class="header" :class="{ 'header--open': isMenuOpen }" @keydown.esc="isMenuOpen = false">
    <div class="container header__inner">
      <NuxtLink to="/" class="header__logo" aria-label="Kivana — на главную" @click="isMenuOpen = false">
        <BrandLogo />
      </NuxtLink>

      <button
        class="header__toggle"
        type="button"
        aria-controls="site-nav"
        :aria-expanded="isMenuOpen"
        :aria-label="isMenuOpen ? 'Закрыть меню' : 'Открыть меню'"
        @click="isMenuOpen = !isMenuOpen"
      >
        <AppIcon :name="isMenuOpen ? 'close' : 'menu'" :size="23" />
      </button>

      <nav id="site-nav" class="header__nav" :class="{ 'header__nav--open': isMenuOpen }" aria-label="Основное меню">
        <div class="header__links">
          <NuxtLink to="/" exact-active-class="header__link--active">Главная</NuxtLink>
          <NuxtLink to="/rooms" active-class="header__link--active">Номера</NuxtLink>
          <NuxtLink to="/services" active-class="header__link--active">Услуги</NuxtLink>
          <NuxtLink to="/contacts" active-class="header__link--active">Контакты</NuxtLink>
          <NuxtLink v-if="user?.role === 'admin'" to="/admin" active-class="header__link--active">Админка</NuxtLink>
        </div>
        <div class="header__actions">
          <NuxtLink v-if="user" class="header__account" to="/account">Личный кабинет</NuxtLink>
          <NuxtLink v-else class="header__account" to="/login">Войти</NuxtLink>
          <NuxtLink class="button header__cta" to="/rooms">
            Забронировать
            <AppIcon name="arrow-up-right" :size="18" />
          </NuxtLink>
        </div>
      </nav>
    </div>
  </header>
</template>

<style scoped>
.header {
  position: sticky;
  top: 0;
  z-index: 20;
  padding-top: var(--safe-top);
  border-bottom: 1px solid var(--border);
  background: #fff;
}

.header__inner {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: space-between;
  min-height: 76px;
  gap: var(--space-2);
}

.header__logo {
  display: inline-flex;
  flex: none;
}

.header__logo:hover {
  text-decoration: none;
}

.header__toggle {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: var(--tap);
  height: var(--tap);
  padding: 0;
  border: 1px solid var(--border);
  border-radius: 14px;
  background: var(--surface);
  color: var(--heading);
  cursor: pointer;
}

.header__nav {
  position: absolute;
  top: calc(100% + 8px);
  right: 20px;
  left: 20px;
  display: none;
  max-height: calc(100dvh - var(--safe-top) - 96px);
  padding: 12px;
  overflow-y: auto;
  border: 1px solid var(--border);
  border-radius: 20px;
  background: rgba(255, 255, 255, 0.98);
  box-shadow: var(--shadow-hover);
}

.header__nav--open {
  display: block;
}

.header__links {
  display: flex;
  flex-direction: column;
}

.header__links a {
  display: flex;
  align-items: center;
  min-height: 46px;
  padding: 0 12px;
  border-radius: 10px;
  color: var(--muted);
  font-size: 0.92rem;
  font-weight: 650;
}

.header__links a:hover,
.header__links a.header__link--active {
  background: var(--surface-warm);
  color: var(--accent-dark);
  text-decoration: none;
}

.header__actions {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
  margin-top: 10px;
  padding-top: 12px;
  border-top: 1px solid var(--border);
}

.header__account {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 46px;
  padding: 0 12px;
  color: var(--accent-dark);
  font-size: 0.88rem;
  font-weight: 700;
}

.header__account:hover {
  text-decoration: none;
}

.header__cta {
  min-height: 46px;
  padding: 10px 18px;
  font-size: 0.88rem;
}

@media (min-width: 640px) {
  .header__nav {
    right: 32px;
    left: 32px;
  }

  .header__links {
    flex-flow: row wrap;
    gap: 4px;
  }
}

@media (min-width: 1024px) {
  .header__inner {
    min-height: 86px;
  }

  .header__toggle {
    display: none;
  }

  .header__nav {
    position: static;
    display: flex;
    align-items: center;
    gap: var(--space-3);
    max-height: none;
    padding: 0;
    overflow: visible;
    border: 0;
    background: none;
    box-shadow: none;
  }

  .header__links {
    flex-wrap: nowrap;
    gap: 3px;
  }

  .header__links a {
    min-height: 42px;
    padding: 0 12px;
    border-radius: 999px;
    font-size: 0.86rem;
  }

  .header__links a.header__link--active {
    background: var(--accent-soft);
  }

  .header__actions {
    display: flex;
    align-items: center;
    gap: 8px;
    margin: 0;
    padding: 0;
    border: 0;
  }

  .header__account {
    min-height: 42px;
    white-space: nowrap;
  }
}

@media (min-width: 1200px) {
  .header__links a {
    padding: 0 15px;
    font-size: 0.9rem;
  }

  .header__cta {
    padding-right: 22px;
    padding-left: 22px;
  }
}
</style>
