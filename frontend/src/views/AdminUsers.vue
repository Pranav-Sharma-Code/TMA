<script setup>
// Screen 7 - Admin views/searches trekkers and activates/deactivates/blacklists/deletes them.
import { ref, computed } from 'vue'
import AsyncState from '../components/AsyncState.vue'
import StatusBadge from '../components/StatusBadge.vue'
import { useLoad } from '../components/useLoad'
import { api } from '../services/api'
import { notify } from '../services/notify'

const {
  data: users,
  loading,
  error,
  reload,
} = useLoad('/admin/users')

const q = ref('')
const busyId = ref(null)   // trekker being changed/deleted right now (disables that row)

const shown = computed(() => {
  return users.value.filter(s => (s.name + s.email).toLowerCase().includes(q.value.toLowerCase()))
})

// Change status (activate/deactivate/blacklist) via the API, then reload the list.
async function setStatus(u, status) {
  busyId.value = u.id
  try {
    await api(`/admin/users/${u.id}/status`, {
      method: 'POST',
      body: { status },
    })
    notify(`${u.name} is now ${status}.`)
    await reload()
  } catch (e) {
    notify(e.message, 'danger')
  } finally {
    busyId.value = null
  }
}

// Permanently delete a trekker (their bookings go too; held slots are freed).
async function remove(u) {
  if (!confirm(`Delete trekker ${u.name}? Their ${u.booking_count} booking(s) will be removed too. This cannot be undone.`)) return
  busyId.value = u.id
  try {
    await api(`/admin/users/${u.id}`, { method: 'DELETE' })
    notify(`Trekker ${u.name} deleted.`)
    await reload()
  } catch (e) {
    notify(e.message, 'danger')
  } finally {
    busyId.value = null
  }
}
</script>

<template>
  <h3>
    Trekkers
  </h3>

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
              :disabled="busyId === u.id"
              @click="setStatus(u, 'Active')"
            >
              Activate
            </button>

            <button
              v-if="u.status === 'Active'"
              class="btn btn-sm btn-outline-secondary me-1"
              :disabled="busyId === u.id"
              @click="setStatus(u, 'Inactive')"
            >
              Deactivate
            </button>

            <button
              v-if="u.status !== 'Blacklisted'"
              class="btn btn-sm btn-outline-danger me-1"
              :disabled="busyId === u.id"
              @click="setStatus(u, 'Blacklisted')"
            >
              Blacklist
            </button>

            <button
              class="btn btn-sm btn-danger"
              :disabled="busyId === u.id"
              @click="remove(u)"
            >
              <span
                v-if="busyId === u.id"
                class="spinner-border spinner-border-sm"
              ></span>
              <template v-else>
                Delete
              </template>
            </button>
          </td>
        </tr>
      </tbody>
    </table>
  </AsyncState>
</template>
