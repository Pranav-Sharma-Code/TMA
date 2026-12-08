<script setup>
// Screen 9 - Staff manages one assigned trek: slots, open/close, mark completed, participants.
import { ref } from 'vue'
import { useRoute } from 'vue-router'
import AsyncState from '../components/AsyncState.vue'
import StatusBadge from '../components/StatusBadge.vue'
import { useLoad } from '../components/useLoad'
import { api } from '../services/api'

const id = useRoute().params.id

const {
  data: t,
  loading,
  error,
  reload,
} = useLoad(`/staff/treks/${id}`, { participants: [] })

const slots = ref(null)
const err = ref('')
const msg = ref('')

// Run a staff action on this trek (update slots or status) and reload the trek.
async function act(path, body) {
  err.value = ''
  msg.value = ''

  try {
    await api(`/staff/treks/${id}${path}`, {
      method: 'POST',
      body,
    })
    msg.value = 'Updated.'
    reload()
  } catch (e) {
    err.value = e.message
  }
}
</script>

<template>
  <router-link to="/staff">
    &larr; Back
  </router-link>

  <AsyncState
    :loading="loading"
    :error="error"
  >
    <h3 class="mt-2">
      {{ t.name }}
      <StatusBadge :status="t.status" />
    </h3>

    <p class="text-muted">
      {{ t.location }} · {{ t.difficulty }} · {{ t.duration }} days · {{ t.start_date }} → {{ t.end_date }}
    </p>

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

    <div class="d-flex flex-wrap gap-2 mb-4 align-items-center">
      <span>
        Slots: <b>{{ t.available_slots }}</b> / {{ t.slots }}
      </span>

      <input
        v-model.number="slots"
        type="number"
        min="0"
        class="form-control form-control-sm w-auto"
        placeholder="Total slots"
      >

      <button
        class="btn btn-sm btn-outline-primary"
        @click="act('/slots', { slots })"
      >
        Update slots
      </button>

      <button
        v-if="t.status === 'Approved' || t.status === 'Closed'"
        class="btn btn-sm btn-success"
        @click="act('/status', { status: 'Open' })"
      >
        Open
      </button>

      <button
        v-if="t.status === 'Open'"
        class="btn btn-sm btn-secondary"
        @click="act('/status', { status: 'Closed' })"
      >
        Close
      </button>

      <button
        v-if="['Open', 'Closed'].includes(t.status)"
        class="btn btn-sm btn-dark"
        @click="act('/status', { status: 'Completed' })"
      >
        Mark completed
      </button>
    </div>

    <h5>
      Participants
    </h5>

    <AsyncState
      :empty="!t.participants.length"
      empty-text="No participants yet."
    >
      <table class="table">
        <thead>
          <tr>
            <th>Name</th>
            <th>Contact</th>
            <th>Status</th>
          </tr>
        </thead>
        <tbody>
          <tr
            v-for="p in t.participants"
            :key="p.id"
          >
            <td>{{ p.name }}</td>
            <td>{{ p.phone }}</td>
            <td>
              <StatusBadge :status="p.status" />
            </td>
          </tr>
        </tbody>
      </table>
    </AsyncState>
  </AsyncState>
</template>
