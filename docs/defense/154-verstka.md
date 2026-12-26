# 154. Вёрстка

*Часть 12. Frontend: Nuxt и Vue* · 154 из 213

- Один файл общих стилей [main.css](../../frontend/app/assets/css/main.css) + `scoped`-стили в компонентах; UI-библиотек нет.
- Локальный шрифт Manrope подключён через `@font-face`; фотографии номеров и гостиницы — AVIF, иконки — inline-SVG из `AppIcon.vue`.
- **CSS-переменные** (`--accent`, `--space-2`, `--radius`) — цвета, отступы и радиусы меняются в одном месте.
- **Mobile-first:** базовые стили — для телефона; `@media (min-width: 640px)` — планшет, `(min-width: 1024px)` — десктоп.
- На узких экранах таблицы админки превращаются в карточки (подписи колонок — из атрибута `data-label`).
- Именование классов в стиле БЭМ: `header__nav--open` (блок__элемент--модификатор).
- Доступность: `aria-label`, `aria-expanded`, `<label for>`, минимальная тач-цель 44 px, `lang="ru"`.
- `viewport-fit=cover` + `env(safe-area-inset-*)` — учёт выреза экрана телефона.

---

**Далее:** [155. Docker с нуля](155-docker-s-nulya.md) →

← [153](153-razbor-bookingform-vue.md) · [оглавление](README.md)
