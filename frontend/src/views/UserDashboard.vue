<script setup>
// Screen 10 - Trekker dashboard: current bookings, cancel, start CSV export.
import { ref, computed } from 'vue'
import AsyncState from '../components/AsyncState.vue'
import StatusBadge from '../components/StatusBadge.vue'
import { useLoad } from '../components/useLoad'
import { api, session, download } from '../services/api'

const {
  data: bookings,
  loading,
  error,
  reload,
} = useLoad('/user/bookings')

const current = computed(() => {
  return bookings.value.filter(b => b.status === 'Booked')
})

const msg = ref('')
const err = ref('')

// Cancel one of my bookings; the backend gives the slot back.
async function cancel(b) {
  err.value = ''

  try {
    await api(`/user/bookings/${b.id}/cancel`, {
      method: 'POST',
    })
    reload()
  } catch (e) {
    err.value = e.message
  }
}

// Start the background CSV export job; the backend returns a job id at once.
async function exportCsv() {
  err.value = ''
  msg.value = ''

  try {
    const { job_id } = await api('/user/export', {
      method: 'POST',
    })
    msg.value = 'Export started. You will be alerted when it is ready.'
    poll(job_id)
  } catch (e) {
    err.value = e.message
  }
}

// Ask the server every 2 seconds if the export job is finished; when done, alert + download.
function poll(job) {
  const timer = setInterval(async () => {
    try {
      const r = await api(`/user/export/${job}`)

      if (r.status === 'done') {
        clearInterval(timer)
        msg.value = 'Your CSV export is ready.'
        download(r.url, 'trek_history.csv')
      }

      if (r.status === 'failed') {
        clearInterval(timer)
        msg.value = ''
        err.value = 'Export failed.'
      }
    } catch {
      clearInterval(timer)
    }
  }, 2000)
}
</script>

<template>
  <h3>
    Welcome, {{ session.name }}
  </h3>

  <div
    v-if="msg"
    class="alert alert-info"
  >
    {{ msg }}
  </div>

  <div
    v-if="err"
    class="alert alert-danger"
  >
    {{ err }}
  </div>

  <div class="mb-3">
    <router-link
      to="/user/treks"
      class="btn btn-success me-2"
    >
      Browse treks
    </router-link>

    <button
      class="btn btn-outline-secondary"
      @click="exportCsv"
    >
      Export history (CSV)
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
              @click="cancel(b)"
            >
              Cancel booking
            </button>
          </div>
        </div>
      </div>
    </div>
  </AsyncState>
</template>
