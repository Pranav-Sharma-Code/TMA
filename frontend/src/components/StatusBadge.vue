<script setup>
// Coloured badge for a status word (Open, Booked, Blacklisted...).
// WHY : consistent status labels on every page (wireframe).
defineProps({
  status: String,
})

const colors = {
  Open: 'success',
  Approved: 'info',
  Pending: 'warning',
  Closed: 'secondary',
  Completed: 'dark',
  Booked: 'success',
  Cancelled: 'danger',
  Active: 'success',
  Blacklisted: 'danger',
  Inactive: 'secondary',
}
</script>

<template>
  <span
    class="badge"
    :class="`bg-${colors[status] || 'secondary'}`"
  >
    {{ status }}
  </span>
</template>
