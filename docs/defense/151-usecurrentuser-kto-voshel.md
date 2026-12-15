# 151. `useCurrentUser` — кто вошёл

*Часть 12. Frontend: Nuxt и Vue* · 151 из 213

[useCurrentUser.ts](../../frontend/app/composables/useCurrentUser.ts): `user` — общее состояние; `refresh()` — запросить
`/api/auth/me` (401 → `null`); `clear()` — обнулить после выхода; `load()` — `refresh` один раз за открытие сайта.
**Composable** — функция с реактивным состоянием, которую можно использовать в любом компоненте: шапка, форма брони,
страница входа видят одного и того же `user`.

---

**Далее:** [152. `auth.global.ts` — закрытые разделы](152-auth-global-ts-zakrytye-razdely.md) →

← [150](150-vozmozhnosti-nuxt-v-proekte.md) · [оглавление](README.md)
