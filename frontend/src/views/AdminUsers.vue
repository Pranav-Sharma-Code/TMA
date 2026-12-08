<script setup>
// Screen 7 - Admin views/searches trekkers and activates/deactivates/blacklists them.
import { ref, computed } from 'vue'
import AsyncState from '../components/AsyncState.vue'
import StatusBadge from '../components/StatusBadge.vue'
import { useLoad } from '../components/useLoad'
import { api } from '../services/api'

const {
  data: users,
  loading,
  error,
  reload,
} = useLoad('/admin/users')

const q = ref('')
const err = ref('')

const shown = computed(() => {
  return users.value.filter(s => (s.name + s.email).toLowerCase().includes(q.value.toLowerCase()))
})

// Change status (approve/open/close or activate/deactivate/blacklist) via the API, then reload the list.
async function setStatus(u, status) {
  try {
    await api(`/admin/users/${u.id}/status`, {
      method: 'POST',
      body: { status },
    })
    reload()
  } catch (e) {
    err.value = e.message
  }
}
</script>

<template>
  <h3>
    Trekkers
  </h3>

  <div
    v-if="err"
    class="alert alert-danger"
  >
    {{ err }}
  </div>

  <input
    v-model="q"
    class="form-control mb-3"
    placeholder="Search trekkers..."
  >

  <AsyncState
    :loading="loading"
    :error="error"
    :empty="!shown.length"
    empty-text="No trekkers found."
  >
    <table class="table align-middle">
      <thead>
        <tr>
          <th>Name</th>
          <th>Email</th>
          <th>Contact</th>
          <th>Bookings</th>
          <th>Status</th>
          <th></th>
        </tr>
      </thead>
      <tbody>
        <tr
          v-for="u in shown"
          :key="u.id"
        >
          <td>{{ u.name }}</td>
          <td>{{ u.email }}</td>
          <td>{{ u.phone }}</td>
          <td>{{ u.booking_count }}</td>
          <td>
            <StatusBadge :status="u.status" />
          </td>
          <td class="text-nowrap">
            <button
              v-if="u.status !== 'Active'"
              class="btn btn-sm btn-outline-success me-1"
              @click="setStatus(u, 'Active')"
            >
              Activate
            </button>

            <button
              v-if="u.status === 'Active'"
              class="btn btn-sm btn-outline-secondary me-1"
              @click="setStatus(u, 'Inactive')"
            >
              Deactivate
            </button>

            <button
              v-if="u.status !== 'Blacklisted'"
              class="btn btn-sm btn-outline-danger"
              @click="setStatus(u, 'Blacklisted')"
            >
              Blacklist
            </button>
          </td>
        </tr>
      </tbody>
    </table>
  </AsyncState>
</template>
