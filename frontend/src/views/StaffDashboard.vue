<script setup>
// Screen 8 - Staff dashboard: only MY assigned treks, with participant counts.
import AsyncState from '../components/AsyncState.vue'
import StatusBadge from '../components/StatusBadge.vue'
import { useLoad } from '../components/useLoad'

const {
  data: treks,
  loading,
  error,
} = useLoad('/staff/treks')
</script>

<template>
  <h3>
    My Assigned Treks
  </h3>

  <AsyncState
    :loading="loading"
    :error="error"
    :empty="!treks.length"
    empty-text="No treks assigned to you yet."
  >
    <div class="row g-3">
      <div
        v-for="t in treks"
        :key="t.id"
        class="col-md-4"
      >
        <div class="card h-100">
          <div class="card-body">
            <h5>
              {{ t.name }}
              <StatusBadge :status="t.status" />
            </h5>

            <p class="mb-1 text-muted">
              {{ t.location }} · {{ t.start_date }} → {{ t.end_date }}
            </p>

            <p>
              Participants: <b>{{ t.participants }}</b> · Slots left: <b>{{ t.available_slots }}</b>
            </p>

            <router-link
              :to="`/staff/treks/${t.id}`"
              class="btn btn-sm btn-success"
            >
              Manage
            </router-link>
          </div>
        </div>
      </div>
    </div>
  </AsyncState>
</template>
