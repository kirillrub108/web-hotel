# 147. Однофайловый компонент Vue

*Часть 12. Frontend: Nuxt и Vue* · 147 из 213

```vue
<script setup lang="ts">        <!-- логика на TypeScript, Composition API -->
defineProps<{ room: Room }>()   // входные данные компонента
</script>

<template>                      <!-- разметка -->
  <h3>{{ room.name }}</h3>
  <NuxtLink :to="'/rooms/' + room.slug">Подробнее</NuxtLink>
</template>

<style scoped>                  /* стили только этого компонента */
</style>
```

---

**Далее:** [148. Однофайловый компонент Vue: реактивность](148-odnofaylovyy-komponent-vue-reaktivnost.md) →

← [146](146-struktura-marshrutizatsiya-po-faylam.md) · [оглавление](README.md)
