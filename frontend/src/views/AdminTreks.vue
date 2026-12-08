<script setup>
// Screen 4 - Admin manages treks: create/edit form, assign staff, search, approve/open/close.
import { ref, computed } from 'vue'
import AsyncState from '../components/AsyncState.vue'
import StatusBadge from '../components/StatusBadge.vue'
import { useLoad } from '../components/useLoad'
import { api } from '../services/api'

const {
  data: treks,
  loading,
  error,
  reload,
} = useLoad('/admin/treks')

const { data: staff } = useLoad('/admin/staff')

const q = ref('')
const msg = ref('')
const err = ref('')

function blank() {
  return {
    id: null,
    name: '',
    location: '',
    difficulty: 'Easy',
    duration: 1,
    slots: 10,
    start_date: '',
    end_date: '',
    staff_id: '',
  }
}

const form = ref(blank())
const today = new Date().toLocaleDateString('en-CA')   // local date as YYYY-MM-DD

const shown = computed(() => {
  return treks.value.filter(t => (t.name + t.location).toLowerCase().includes(q.value.toLowerCase()))
})

// Validate, then send the form to the API (POST to create, PUT to update) and refresh.
async function save() {
  err.value = ''
  msg.value = ''

  const f = form.value

  if (!f.id && f.start_date < today) {
    err.value = 'Start date cannot be in the past.'
    return
  }

  if (f.end_date < f.start_date) {
    err.value = 'End date must be on/after start date.'
    return
  }

  try {
    const path = f.id ? `/admin/treks/${f.id}` : '/admin/treks'
    const method = f.id ? 'PUT' : 'POST'

    await api(path, {
      method,
      body: f,
    })

    msg.value = 'Saved.'
    form.value = blank()
    reload()
  } catch (e) {
    err.value = e.message
  }
}

// Change status (approve/open/close or activate/deactivate/blacklist) via the API, then reload the list.
async function setStatus(t, status) {
  try {
    await api(`/admin/treks/${t.id}/status`, {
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
    Manage Treks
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
    @submit.prevent="save"
  >
    <div class="col-md-4">
      <input
        v-model="form.name"
        class="form-control"
        placeholder="Trek name"
        required
      >
    </div>

    <div class="col-md-4">
      <input
        v-model="form.location"
        class="form-control"
        placeholder="Location"
        required
      >
    </div>

    <div class="col-md-2">
      <select
        v-model="form.difficulty"
        class="form-select"
      >
        <option>Easy</option>
        <option>Moderate</option>
        <option>Hard</option>
      </select>
    </div>

    <div class="col-md-2">
      <input
        v-model.number="form.duration"
        type="number"
        min="1"
        class="form-control"
        placeholder="Days"
        required
      >
    </div>

    <div class="col-md-2">
      <input
        v-model.number="form.slots"
        type="number"
        min="1"
        class="form-control"
        placeholder="Slots"
        required
      >
    </div>

    <div class="col-md-3">
      <input
        v-model="form.start_date"
        type="date"
        :min="form.id ? null : today"
        class="form-control"
        required
      >
    </div>

    <div class="col-md-3">
      <input
        v-model="form.end_date"
        type="date"
        class="form-control"
        required
      >
    </div>

    <div class="col-md-4">
      <select
        v-model="form.staff_id"
        class="form-select"
      >
        <option value="">— Assign staff —</option>
        <option
          v-for="s in staff"
          :key="s.id"
          :value="s.id"
        >
          {{ s.name }}
        </option>
      </select>
    </div>

    <div class="col-md-2">
      <button class="btn btn-success w-100">
        {{ form.id ? 'Update' : 'Create' }}
      </button>
    </div>
  </form>

  <input
    v-model="q"
    class="form-control mb-3"
    placeholder="Search treks..."
  >

  <AsyncState
    :loading="loading"
    :error="error"
    :empty="!shown.length"
    empty-text="No treks found."
  >
    <div class="table-responsive">
      <table class="table align-middle">
        <thead>
          <tr>
            <th>Name</th>
            <th>Location</th>
            <th>Difficulty</th>
            <th>Days</th>
            <th>Slots</th>
            <th>Staff</th>
            <th>Status</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          <tr
            v-for="t in shown"
            :key="t.id"
          >
            <td>{{ t.name }}</td>
            <td>{{ t.location }}</td>
            <td>{{ t.difficulty }}</td>
            <td>{{ t.duration }}</td>
            <td>{{ t.available_slots }}/{{ t.slots }}</td>
            <td>{{ t.staff || '—' }}</td>
            <td>
              <StatusBadge :status="t.status" />
            </td>
            <td class="text-nowrap">
              <button
                class="btn btn-sm btn-outline-primary me-1"
                @click="form = { ...t }"
              >
                Edit
              </button>

              <button
                v-if="t.status === 'Pending'"
                class="btn btn-sm btn-outline-success me-1"
                @click="setStatus(t, 'Approved')"
              >
                Approve
              </button>

              <button
                v-if="t.status === 'Approved'"
                class="btn btn-sm btn-outline-success me-1"
                @click="setStatus(t, 'Open')"
              >
                Open
              </button>

              <button
                v-if="t.status === 'Open'"
                class="btn btn-sm btn-outline-secondary"
                @click="setStatus(t, 'Closed')"
              >
                Close
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </AsyncState>
</template>
