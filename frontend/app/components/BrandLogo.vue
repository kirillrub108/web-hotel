<script setup lang="ts">
defineProps<{ inverse?: boolean }>()
</script>

<template>
  <span class="brand" :class="{ 'brand--inverse': inverse }">
    <span class="brand__mark"><AppIcon name="leaf" :size="25" /></span>
    <span class="brand__text">
      <strong>Kivana</strong>
      <small>гостиница · Ярославль</small>
    </span>
  </span>
</template>

<style scoped>
.brand {
  display: inline-flex;
  align-items: center;
  gap: 11px;
  color: var(--heading);
}

.brand__mark {
  display: grid;
  width: 43px;
  height: 43px;
  place-items: center;
  border-radius: 14px;
  background: var(--accent-deep);
  color: var(--lime);
}

.brand__text {
  display: flex;
  flex-direction: column;
  line-height: 1;
}

.brand__text strong {
  font-size: 1.5rem;
  font-weight: 800;
  letter-spacing: -0.045em;
}

.brand__text small {
  margin-top: 6px;
  color: var(--muted);
  font-size: 0.61rem;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.brand--inverse {
  color: #fff;
}

.brand--inverse .brand__mark {
  background: var(--lime);
  color: var(--accent-deep);
}

.brand--inverse .brand__text small {
  color: #a9c2b3;
}
</style>
