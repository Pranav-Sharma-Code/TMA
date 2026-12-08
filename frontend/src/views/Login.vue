<script setup>
// Screen 1 - Login for all roles.
// HOW : POST /auth/login -> save token/role -> open that role's dashboard.
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { api, session } from '../services/api'

const router = useRouter()

const form = ref({
  email: '',
  password: '',
})

const error = ref('')
const busy = ref(false)

const home = {
  admin: '/admin',
  staff: '/staff',
  user: '/user',
}

// Validate the form, call the API, then redirect on success or show the error.
async function submit() {
  error.value = ''

  if (!form.value.email || !form.value.password) {
    error.value = 'Email and password are required.'
    return
  }

  busy.value = true

  try {
    const res = await api('/auth/login', {
      method: 'POST',
      body: form.value,
    })
    session.set(res)
    router.push(home[res.role] || '/login')
  } catch (e) {
    error.value = e.message
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <div class="row justify-content-center">
    <div class="col-md-5">
      <div class="card shadow-sm">
        <div class="card-body">
          <h3 class="mb-3">
            Trekking Management — Login
          </h3>

          <div
            v-if="error"
            class="alert alert-danger"
          >
            {{ error }}
          </div>

          <form @submit.prevent="submit">
            <div class="mb-3">
              <label class="form-label">
                Email
              </label>
              <input
                v-model="form.email"
                type="email"
                class="form-control"
                required
              >
            </div>

            <div class="mb-3">
              <label class="form-label">
                Password
              </label>
              <input
                v-model="form.password"
                type="password"
                class="form-control"
                required
              >
            </div>

            <button
              class="btn btn-success w-100"
              :disabled="busy"
            >
              Login
            </button>
          </form>

          <p class="mt-3 mb-0">
            New trekker?
            <router-link to="/register">Register</router-link>
          </p>
        </div>
      </div>
    </div>
  </div>
</template>
