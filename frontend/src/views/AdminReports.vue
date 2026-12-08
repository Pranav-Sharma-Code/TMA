<script setup>
// Admin reports & statistics: treks/bookings by status, popular treks, all bookings.
import AsyncState from '../components/AsyncState.vue'
import StatusBadge from '../components/StatusBadge.vue'
import { useLoad } from '../components/useLoad'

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
</script>

<template>
  <h3>
    Reports
  </h3>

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
