<script setup lang="ts">
import type { DisplayStatus } from '~/types'

defineProps<{ status: DisplayStatus }>()
</script>

<template>
  <span class="status" :class="`status--${status}`">{{ STATUS_LABELS[status] }}</span>
</template>

<style scoped>
.status {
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

.status--pending {
  border-color: #eadfbd;
  background: #f7f1df;
  color: #826522;
}

.status--confirmed,
.status--in_stay {
  background: #e7f3ec;
  color: var(--success);
}

.status--in_stay {
  box-shadow: inset 0 0 0 1px var(--success);
}

.status--declined {
  background: #f8e9e7;
  color: var(--danger);
}

.status--completed,
.status--cancelled {
  background: #f1eeec;
  color: var(--muted);
}
</style>
