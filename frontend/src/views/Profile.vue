<script setup>
// Trekker profile: edit name and contact number (email is the login id, so read-only).
import { ref } from 'vue'
import AsyncState from '../components/AsyncState.vue'
import { useLoad } from '../components/useLoad'
import { api } from '../services/api'

const {
  data: p,
  loading,
  error,
} = useLoad('/user/profile', {})

const msg = ref('')
const err = ref('')

// Validate, then send the form to the API (POST to create, PUT to update) and refresh.
async function save() {
  err.value = ''
  msg.value = ''

  if (!/^\d{10}$/.test(p.value.phone || '')) {
    err.value = 'Contact number must be 10 digits.'
    return
  }

  try {
    await api('/user/profile', {
      method: 'PUT',
      body: {
        name: p.value.name,
        phone: p.value.phone,
      },
    })
    localStorage.setItem('name', p.value.name)
    msg.value = 'Profile updated.'
  } catch (e) {
    err.value = e.message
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

      <button class="btn btn-success">
        Save
      </button>
    </form>
  </AsyncState>
</template>
