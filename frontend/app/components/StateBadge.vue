<script setup lang="ts">
import type { HousekeepingStatus, OrderStatus } from '~/types'

// Бейдж заказа услуги или уборки. Подпись приходит снаружи: у заказа и уборки она разная («Выполнен» и «Выполнена»).
defineProps<{ status: OrderStatus | HousekeepingStatus, label: string }>()
</script>

<template>
  <span class="state" :class="`state--${status}`">{{ label }}</span>
</template>

<style scoped>
.state {
  display: inline-flex;
  align-items: center;
  min-height: 27px;
  padding: 4px 11px;
  border: 1px solid transparent;
  border-radius: 999px;
  font-size: 0.78rem;
  font-weight: 700;
  white-space: nowrap;
}

.state--new,
.state--planned {
  border-color: #eadfbd;
  background: #f7f1df;
  color: #826522;
}

.state--accepted,
.state--done {
  background: #e7f3ec;
  color: var(--success);
}

.state--cancelled,
.state--skipped {
  background: #f1eeec;
  color: var(--muted);
}
</style>
