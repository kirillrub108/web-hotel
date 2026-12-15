# 152. `auth.global.ts` — закрытые разделы

*Часть 12. Frontend: Nuxt и Vue* · 152 из 213

```ts
export default defineNuxtRouteMiddleware(async (to) => {
  const isAdminArea = inSection(to.path, '/admin')
  if (!isAdminArea && !inSection(to.path, '/account')) return     // открытая страница
  const { user, load } = useCurrentUser()
  await load()
  if (!user.value) return navigateTo({ path: '/login', query: { next: to.fullPath } })
  if (isAdminArea && user.value.role !== 'admin') return navigateTo('/account')
})
```

Суффикс `.global` — выполняется при каждом переходе. Не вошёл → на вход с запоминанием адреса (`next`).
Гость в `/admin` → в кабинет. Проверка идёт до отрисовки, при SSR браузер сразу получает редирект.

---

**Далее:** [153. Разбор `BookingForm.vue`](153-razbor-bookingform-vue.md) →

← [151](151-usecurrentuser-kto-voshel.md) · [оглавление](README.md)
