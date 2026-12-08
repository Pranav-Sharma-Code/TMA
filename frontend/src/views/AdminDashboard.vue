<script setup>
// Screen 3 - Admin dashboard: total treks/users/staff/bookings + recent bookings.
import AsyncState from '../components/AsyncState.vue'
import StatusBadge from '../components/StatusBadge.vue'
import { useLoad } from '../components/useLoad'

const initialDashboard = {
  counts: {},
  recent_bookings: [],
}

const {
  data,
  loading,
  error,
} = useLoad('/admin/dashboard', initialDashboard)

const cards = {
  treks: 'Total Treks',
  users: 'Total Users',
  staff: 'Total Staff',
  bookings: 'Total Bookings',
}
</script>

<template>
  <h3>
    Admin Dashboard
  </h3>

  <AsyncState
    :loading="loading"
    :error="error"
  >
    <div class="row g-3 mb-4">
      <div
        v-for="(label, key) in cards"
        :key="key"
        class="col-6 col-md-3"
      >
        <div class="card text-center">
          <div class="card-body">
            <div class="fs-2">
              {{ data.counts[key] ?? 0 }}
            </div>
            <div class="text-muted">
              {{ label }}
            </div>
          </div>
        </div>
      </div>
    </div>

    <h5>
      Recent Bookings
    </h5>

    <AsyncState
      :empty="!data.recent_bookings.length"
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
            v-for="b in data.recent_bookings"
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
  </AsyncState>
</template>
