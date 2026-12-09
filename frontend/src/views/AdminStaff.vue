<script setup>
// Screens 5 + 6 - Admin creates Trek Staff accounts and activates/deactivates/blacklists/deletes them.
import { ref, computed } from 'vue'
import AsyncState from '../components/AsyncState.vue'
import StatusBadge from '../components/StatusBadge.vue'
import { useLoad } from '../components/useLoad'
import { api } from '../services/api'
import { notify } from '../services/notify'

const {
  data: staff,
  loading,
  error,
  reload,
} = useLoad('/admin/staff')

function blank() {
  return { name: '', email: '', phone: '', password: '' }
}

const form = ref(blank())
const q = ref('')
const busyId = ref(null)   // staff member being changed/deleted right now (disables that row)

const shown = computed(() => {
  return staff.value.filter(s => (s.name + s.email).toLowerCase().includes(q.value.toLowerCase()))
})

// Create a new staff account via the API, then clear the form and reload the list.
async function create() {
  try {
    await api('/admin/staff', { method: 'POST', body: form.value })
    notify(`Staff account for ${form.value.name} created.`)
    form.value = blank()
    await reload()
  } catch (e) {
    notify(e.message, 'danger')
  }
}

// Change status (activate/deactivate/blacklist) via the API, then reload the list.
async function setStatus(s, status) {
  busyId.value = s.id
  try {
    await api(`/admin/staff/${s.id}/status`, {
      method: 'POST',
      body: { status },
    })
    notify(`${s.name} is now ${status}.`)
    await reload()
  } catch (e) {
    notify(e.message, 'danger')
  } finally {
    busyId.value = null
  }
}

// Permanently delete a staff account; their treks become unassigned (Admin can reassign them).
async function remove(s) {
  const treks = s.trek_count ? ` Their ${s.trek_count} trek(s) will become unassigned.` : ''
  if (!confirm(`Delete staff ${s.name}?${treks} This cannot be undone.`)) return
  busyId.value = s.id
  try {
    await api(`/admin/staff/${s.id}`, { method: 'DELETE' })
    notify(`Staff ${s.name} deleted.`)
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
    Trek Staff
  </h3>

  <form
    class="card card-body mb-4 row g-2 flex-row"
    @submit.prevent="create"
  >
    <div class="col-md-3">
      <input
        v-model="form.name"
        class="form-control"
        placeholder="Name"
        required
      >
    </div>

    <div class="col-md-3">
      <input
        v-model="form.email"
        type="email"
        class="form-control"
        placeholder="Email"
        required
      >
    </div>

    <div class="col-md-2">
      <input
        v-model="form.phone"
        class="form-control"
        placeholder="Contact"
        required
      >
    </div>

    <div class="col-md-2">
      <input
        v-model="form.password"
        type="password"
        minlength="6"
        class="form-control"
        placeholder="Initial password"
        required
      >
    </div>

    <div class="col-md-2">
      <button class="btn btn-success w-100">
        Create
      </button>
    </div>
  </form>

  <input
    v-model="q"
    class="form-control mb-3"
    placeholder="Search staff..."
  >

  <AsyncState
    :loading="loading"
    :error="error"
    :empty="!shown.length"
    empty-text="No staff found."
  >
    <table class="table align-middle">
      <thead>
        <tr>
          <th>Name</th>
          <th>Email</th>
          <th>Contact</th>
          <th>Treks</th>
          <th>Status</th>
          <th></th>
        </tr>
      </thead>
      <tbody>
        <tr
          v-for="s in shown"
          :key="s.id"
        >
          <td>{{ s.name }}</td>
          <td>{{ s.email }}</td>
          <td>{{ s.phone }}</td>
          <td>{{ s.trek_count }}</td>
          <td>
            <StatusBadge :status="s.status" />
          </td>
          <td class="text-nowrap">
            <button
              v-if="s.status !== 'Active'"
              class="btn btn-sm btn-outline-success me-1"
              :disabled="busyId === s.id"
              @click="setStatus(s, 'Active')"
            >
              Activate
            </button>

            <button
              v-if="s.status === 'Active'"
              class="btn btn-sm btn-outline-secondary me-1"
              :disabled="busyId === s.id"
              @click="setStatus(s, 'Inactive')"
            >
              Deactivate
            </button>

            <button
              v-if="s.status !== 'Blacklisted'"
              class="btn btn-sm btn-outline-danger me-1"
              :disabled="busyId === s.id"
              @click="setStatus(s, 'Blacklisted')"
            >
              Blacklist
            </button>

            <button
              class="btn btn-sm btn-danger"
              :disabled="busyId === s.id"
              @click="remove(s)"
            >
              <span
                v-if="busyId === s.id"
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
