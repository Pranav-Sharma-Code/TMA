<script setup>
// Screen 12 - Trekking history: every booking with its status (booked, cancelled, completed).
import AsyncState from '../components/AsyncState.vue'
import StatusBadge from '../components/StatusBadge.vue'
import { useLoad } from '../components/useLoad'

const {
  data: rows,
  loading,
  error,
} = useLoad('/user/bookings')
</script>

<template>
  <h3>
    Trekking History
  </h3>

  <AsyncState
    :loading="loading"
    :error="error"
    :empty="!rows.length"
    empty-text="No bookings yet."
  >
    <table class="table">
      <thead>
        <tr>
          <th>Trek</th>
          <th>Location</th>
          <th>Dates</th>
          <th>Booked on</th>
          <th>Status</th>
        </tr>
      </thead>
      <tbody>
        <tr
          v-for="b in rows"
          :key="b.id"
        >
          <td>{{ b.trek }}</td>
          <td>{{ b.location }}</td>
          <td>{{ b.start_date }} → {{ b.end_date }}</td>
          <td>{{ b.date }}</td>
          <td>
            <StatusBadge :status="b.status" />
          </td>
        </tr>
      </tbody>
    </table>
  </AsyncState>
</template>
