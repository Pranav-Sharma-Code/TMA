<script setup>
// Screens 5 + 6 - Admin creates Trek Staff accounts and activates/deactivates/blacklists them.
import { ref, computed } from 'vue'
import AsyncState from '../components/AsyncState.vue'
import StatusBadge from '../components/StatusBadge.vue'
import { useLoad } from '../components/useLoad'
import { api } from '../services/api'

const {
  data: staff,
  loading,
  error,
  reload,
} = useLoad('/admin/staff')

const form = ref({
  name: '',
  email: '',
  phone: '',
  password: '',
})

const q = ref('')
const msg = ref('')
const err = ref('')

const shown = computed(() => {
  return staff.value.filter(s => (s.name + s.email).toLowerCase().includes(q.value.toLowerCase()))
})

// Create a new staff account via the API, then clear the form and reload the list.
async function create() {
  err.value = ''
  msg.value = ''

  try {
    await api('/admin/staff', {
      method: 'POST',
      body: form.value,
    })

    msg.value = 'Staff account created.'
    form.value = {
      name: '',
      email: '',
      phone: '',
      password: '',
    }
    reload()
  } catch (e) {
    err.value = e.message
  }
}

// Change status (approve/open/close or activate/deactivate/blacklist) via the API, then reload the list.
async function setStatus(s, status) {
  try {
    await api(`/admin/staff/${s.id}/status`, {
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
    Trek Staff
  </h3>

  <div
    v-if="msg"
    class="alert alert-success"
  >
    {{ msg }}
  </div>

  <div
    v-if="err"
    class="alert alert-danger"
  >
    {{ err }}
  </div>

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
              @click="setStatus(s, 'Active')"
            >
              Activate
            </button>

            <button
              v-if="s.status === 'Active'"
              class="btn btn-sm btn-outline-secondary me-1"
              @click="setStatus(s, 'Inactive')"
            >
              Deactivate
            </button>

            <button
              v-if="s.status !== 'Blacklisted'"
              class="btn btn-sm btn-outline-danger"
              @click="setStatus(s, 'Blacklisted')"
            >
              Blacklist
            </button>
          </td>
        </tr>
      </tbody>
    </table>
  </AsyncState>
</template>
