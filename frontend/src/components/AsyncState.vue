<script setup>
// Shows loading spinner / error / empty message, otherwise the page content.
// WHY : requirement - useful loading and empty states; avoids repeating this in every page.
defineProps({
  loading: Boolean,
  error: String,
  empty: Boolean,
  emptyText: {
    type: String,
    default: 'Nothing here yet.',
  },
})
</script>

<template>
  <div
    v-if="loading"
    class="d-flex justify-content-center align-items-center py-4 text-muted"
  >
    <div class="spinner-border spinner-border-sm">
    Loading...
    </div>
  </div>

  <div
    v-else-if="error"
    class="alert alert-danger"
  >
    {{ error }}
  </div>

  <div
    v-else-if="empty"
    class="text-center text-muted py-4"
  >
    {{ emptyText }}
  </div>

  <slot v-else />
</template>
