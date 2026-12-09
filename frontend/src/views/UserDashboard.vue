<script setup>
// Screen 10 - Trekker dashboard: current bookings, cancel, start CSV export.
import { ref, computed } from 'vue'
import AsyncState from '../components/AsyncState.vue'
import StatusBadge from '../components/StatusBadge.vue'
import { useLoad } from '../components/useLoad'
import { api, session, download, waitForJob } from '../services/api'
import { notify } from '../services/notify'

const {
  data: bookings,
  loading,
  error,
  reload,
} = useLoad('/user/bookings')

const current = computed(() => {
  return bookings.value.filter(b => b.status === 'Booked')
})

const cancellingId = ref(null)   // booking being cancelled right now (shows a spinner)
const exporting = ref(false)     // true from click until the CSV is downloaded or fails

// Cancel one of my bookings; the backend gives the slot back.
async function cancel(b) {
  if (!confirm(`Cancel your booking for ${b.trek}?`)) return
  cancellingId.value = b.id

  try {
    await api(`/user/bookings/${b.id}/cancel`, {
      method: 'POST',
    })
    notify(`Booking for ${b.trek} cancelled.`)
    await reload()
  } catch (e) {
    notify(e.message, 'danger')
  } finally {
    cancellingId.value = null
  }
}

// CSV export runs as a background job:
// 1. ask the backend to start it  2. wait until it is done  3. download the file.
async function exportCsv() {
  exporting.value = true

  try {
    const { job_id } = await api('/user/export', { method: 'POST' })
    notify('Export started - your CSV will download when it is ready.', 'info')

    const job = await waitForJob(`/user/export/${job_id}`)
    if (job.status === 'failed') throw new Error('Export failed.')

    await download(job.url, 'trek_history.csv')
    notify('Your CSV export is ready.')
  } catch (e) {
    notify(e.message, 'danger')
  } finally {
    exporting.value = false
  }
}
</script>

<template>
  <h3>
    Welcome, {{ session.name }}
  </h3>

  <div class="mb-3">
    <router-link
      to="/user/treks"
      class="btn btn-success me-2"
    >
      Browse treks
    </router-link>

    <button
      class="btn btn-outline-secondary"
      :disabled="exporting"
      @click="exportCsv"
    >
      <span
        v-if="exporting"
        class="spinner-border spinner-border-sm me-1"
      ></span>
      {{ exporting ? 'Preparing CSV...' : 'Export history (CSV)' }}
    </button>
  </div>

  <h5>
    Current bookings
  </h5>

  <AsyncState
    :loading="loading"
    :error="error"
    :empty="!current.length"
    empty-text="No current bookings."
  >
    <div class="row g-3">
      <div
        v-for="b in current"
        :key="b.id"
        class="col-md-4"
      >
        <div class="card">
          <div class="card-body">
            <h6>
              {{ b.trek }}
              <StatusBadge :status="b.status" />
            </h6>

            <p class="text-muted mb-2">
              {{ b.location }} · {{ b.start_date }}
            </p>

            <button
              class="btn btn-sm btn-outline-danger"
              :disabled="cancellingId !== null"
              @click="cancel(b)"
            >
              <span
                v-if="cancellingId === b.id"
                class="spinner-border spinner-border-sm me-1"
              ></span>
              {{ cancellingId === b.id ? 'Cancelling...' : 'Cancel booking' }}
            </button>
          </div>
        </div>
      </div>
    </div>
  </AsyncState>
</template>
