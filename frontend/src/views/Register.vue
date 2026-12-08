<script setup>
// Screen 2 - Registration as a Trekker or as Trek Staff (staff accounts wait for Admin approval).
// HOW : validate in the browser for quick feedback; the backend validates again (authoritative).
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { api } from '../services/api'

const router = useRouter()

const f = ref({
  role: 'user',
  name: '',
  email: '',
  phone: '',
  password: '',
  confirm: '',
})

const done = ref('')
const error = ref('')
const busy = ref(false)

// Validate the form, call the API, then redirect on success or show the error.
async function submit() {
  error.value = ''

  if (f.value.password.length < 6) {
    error.value = 'Password must be at least 6 characters.'
    return
  }

  if (f.value.password !== f.value.confirm) {
    error.value = 'Passwords do not match.'
    return
  }

  if (!/^\d{10}$/.test(f.value.phone)) {
    error.value = 'Contact number must be 10 digits.'
    return
  }

  busy.value = true

  try {
    const { confirm, ...body } = f.value
    const res = await api('/auth/register', {
      method: 'POST',
      body,
    })

    if (res.role === 'staff') {
      done.value = 'Registered. The Admin must activate your staff account before you can log in.'
      return
    }

    router.push('/login')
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
            Registration
          </h3>

          <div
            v-if="done"
            class="alert alert-success"
          >
            {{ done }}
            <router-link to="/login">Go to login</router-link>
          </div>

          <div
            v-if="error"
            class="alert alert-danger"
          >
            {{ error }}
          </div>

          <form
            v-if="!done"
            @submit.prevent="submit"
          >
            <div class="mb-2">
              <label class="form-label">
                Register as
              </label>
              <select
                v-model="f.role"
                class="form-select"
              >
                <option value="user">Trekker</option>
                <option value="staff">Trek Staff</option>
              </select>
            </div>

            <div class="mb-2">
              <label class="form-label">
                Name
              </label>
              <input
                v-model="f.name"
                class="form-control"
                required
              >
            </div>

            <div class="mb-2">
              <label class="form-label">
                Email
              </label>
              <input
                v-model="f.email"
                type="email"
                class="form-control"
                required
              >
            </div>

            <div class="mb-2">
              <label class="form-label">
                Contact number
              </label>
              <input
                v-model="f.phone"
                class="form-control"
                required
              >
            </div>

            <div class="mb-2">
              <label class="form-label">
                Password
              </label>
              <input
                v-model="f.password"
                type="password"
                class="form-control"
                required
              >
            </div>

            <div class="mb-3">
              <label class="form-label">
                Confirm password
              </label>
              <input
                v-model="f.confirm"
                type="password"
                class="form-control"
                required
              >
            </div>

            <button
              class="btn btn-success w-100"
              :disabled="busy"
            >
              Register
            </button>
          </form>

          <p class="mt-3 mb-0">
            Have an account?
            <router-link to="/login">Login</router-link>
          </p>
        </div>
      </div>
    </div>
  </div>
</template>
