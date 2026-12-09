<script setup>
// Admin reports & statistics: treks/bookings by status, popular treks, all bookings.
import { ref } from 'vue'
import AsyncState from '../components/AsyncState.vue'
import StatusBadge from '../components/StatusBadge.vue'
import { useLoad } from '../components/useLoad'
import { api, fetchText, waitForJob } from '../services/api'
import { notify } from '../services/notify'

const initialReport = {
  treks_by_status: {},
  bookings_by_status: {},
  popular_treks: [],
}

const {
  data: r,
  loading,
  error,
} = useLoad('/admin/reports', initialReport)

const { data: bookings } = useLoad('/admin/bookings')

const generating = ref(false)
const reportHtml = ref('')   // the generated report, shown in a card on this page

// The monthly report runs as a background job (it is also emailed to the Admin):
// 1. ask the backend to start it  2. wait until it is done  3. show it on this page.
async function generateMonthlyReport() {
  generating.value = true

  try {
    const { job_id } = await api('/admin/reports/monthly', { method: 'POST' })
    notify('Generating the report...', 'info')

    const job = await waitForJob(`/admin/reports/monthly/${job_id}`)
    if (job.status === 'failed') throw new Error('Report generation failed.')

    reportHtml.value = await fetchText(job.url)
    notify('Report ready and emailed to the Admin.')
  } catch (e) {
    notify(e.message, 'danger')
  } finally {
    generating.value = false
  }
}
</script>

<template>
  <div class="d-flex justify-content-between align-items-center mb-3">
    <h3 class="mb-0">
      Reports
    </h3>

    <button
      class="btn btn-success"
      :disabled="generating"
      @click="generateMonthlyReport"
    >
      <span
        v-if="generating"
        class="spinner-border spinner-border-sm me-1"
      ></span>
      {{ generating ? 'Generating...' : 'Generate monthly report now' }}
    </button>
  </div>

  <!-- sandbox="" = the report is displayed only; nothing inside it can run scripts -->
  <div
    v-if="reportHtml"
    class="card mb-4"
  >
    <div class="card-header d-flex justify-content-between align-items-center">
      Monthly report
      <button
        class="btn-close"
        aria-label="Close"
        @click="reportHtml = ''"
      ></button>
    </div>
    <iframe
      sandbox=""
      :srcdoc="reportHtml"
      title="Monthly report"
      class="w-100 border-0"
      style="height: 260px"
    ></iframe>
  </div>

  <AsyncState
    :loading="loading"
    :error="error"
  >
    <div class="row g-3 mb-4">
      <div class="col-md-4">
        <div class="card card-body">
          <h6>
            Treks by status
          </h6>

          <div
            v-for="(n, s) in r.treks_by_status"
            :key="s"
          >
            <StatusBadge :status="s" />
            {{ n }}
          </div>

          <div
            v-if="!Object.keys(r.treks_by_status).length"
            class="text-muted"
          >
            No treks.
          </div>
        </div>
      </div>

      <div class="col-md-4">
        <div class="card card-body">
          <h6>
            Bookings by status
          </h6>

          <div
            v-for="(n, s) in r.bookings_by_status"
            :key="s"
          >
            <StatusBadge :status="s" />
            {{ n }}
          </div>

          <div
            v-if="!Object.keys(r.bookings_by_status).length"
            class="text-muted"
          >
            No bookings.
          </div>
        </div>
      </div>

      <div class="col-md-4">
        <div class="card card-body">
          <h6>
            Popular treks
          </h6>

          <div
            v-for="p in r.popular_treks"
            :key="p.name"
          >
            {{ p.name }} — {{ p.bookings }}
          </div>

          <div
            v-if="!r.popular_treks.length"
            class="text-muted"
          >
            No data yet.
          </div>
        </div>
      </div>
    </div>
  </AsyncState>

  <h5>
    All bookings
  </h5>

  <AsyncState
    :empty="!bookings.length"
    empty-text="No bookings yet."
  >
    <table class="table">
      <thead>
        <tr>
          <th>User</th>
          <th>Trek</th>
          <th>Date</th>
          <th>Status</th>
        </tr>
      </thead>
      <tbody>
        <tr
          v-for="b in bookings"
          :key="b.id"
        >
          <td>{{ b.user }}</td>
          <td>{{ b.trek }}</td>
          <td>{{ b.date }}</td>
          <td>
            <StatusBadge :status="b.status" />
          </td>
        </tr>
      </tbody>
    </table>
  </AsyncState>
</template>
