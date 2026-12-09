<script setup>
// My Profile - used by trekkers AND staff: edit name and contact number
// (email is the login id, so read-only).
// The API path follows the role: /user/profile or /staff/profile.
import { ref } from 'vue'
import AsyncState from '../components/AsyncState.vue'
import { useLoad } from '../components/useLoad'
import { api, session } from '../services/api'
import { notify } from '../services/notify'

const path = `/${session.role}/profile`

const {
  data: p,
  loading,
  error,
} = useLoad(path, {})

const saving = ref(false)

// Validate, then send the form to the API and show the result as a toast.
async function save() {
  if (!/^\d{10}$/.test(p.value.phone || '')) {
    notify('Contact number must be 10 digits.', 'danger')
    return
  }

  saving.value = true
  try {
    await api(path, {
      method: 'PUT',
      body: {
        name: p.value.name,
        phone: p.value.phone,
      },
    })
    localStorage.setItem('name', p.value.name)
    notify('Profile updated.')
  } catch (e) {
    notify(e.message, 'danger')
  } finally {
    saving.value = false
  }
}
</script>

<template>
  <h3>
    My Profile
  </h3>

  <AsyncState
    :loading="loading"
    :error="error"
  >
    <form
      class="card card-body"
      style="max-width: 480px"
      @submit.prevent="save"
    >
      <div class="mb-2">
        <label class="form-label">
          Email
        </label>
        <input
          :value="p.email"
          class="form-control"
          disabled
        >
      </div>

      <div class="mb-2">
        <label class="form-label">
          Name
        </label>
        <input
          v-model="p.name"
          class="form-control"
          required
        >
      </div>

      <div class="mb-3">
        <label class="form-label">
          Contact number
        </label>
        <input
          v-model="p.phone"
          class="form-control"
          required
        >
      </div>

      <button
        class="btn btn-success"
        :disabled="saving"
      >
        <span
          v-if="saving"
          class="spinner-border spinner-border-sm me-1"
        ></span>
        {{ saving ? 'Saving...' : 'Save' }}
      </button>
    </form>
  </AsyncState>
</template>
