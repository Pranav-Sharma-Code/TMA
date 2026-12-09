<script setup>
// Screen 11 - Trekker browses treks with search + difficulty/duration filters and books.
// The Book button is disabled when not Open / full / already booked (the backend still enforces it).
import { ref, computed } from 'vue'
import AsyncState from '../components/AsyncState.vue'
import { useLoad } from '../components/useLoad'
import { api } from '../services/api'
import { notify } from '../services/notify'

const {
  data: treks,
  loading,
  error,
  reload,
} = useLoad('/user/treks')

const f = ref({
  q: '',
  difficulty: '',
  duration: '',
})

const bookingId = ref(null)   // id of the trek being booked right now (shows a spinner)

const shown = computed(() => {
  return treks.value.filter((t) => {
    const matchesSearch = (t.name + t.location).toLowerCase().includes(f.value.q.toLowerCase())
    const matchesDifficulty = !f.value.difficulty || t.difficulty === f.value.difficulty
    const matchesDuration = !f.value.duration || t.duration <= Number(f.value.duration)
    return matchesSearch && matchesDifficulty && matchesDuration
  })
})

// Book a trek. The backend decides (Open? slots left? already booked?) and returns an error if not allowed.
async function book(t) {
  bookingId.value = t.id

  try {
    await api(`/user/treks/${t.id}/book`, {
      method: 'POST',
    })
    notify(`Booked ${t.name}! A confirmation email is on its way.`)
    await reload()
  } catch (e) {
    notify(e.message, 'danger')
  } finally {
    bookingId.value = null
  }
}

// Label for the Book button: explains why it's disabled, if it is.
function bookLabel(t) {
  if (bookingId.value === t.id) return 'Booking...'
  if (t.booked) return 'Already booked'
  if (t.status !== 'Open') return 'Not open'
  if (t.available_slots < 1) return 'Full'
  return 'Book'
}

function bookDisabled(t) {
  return bookingId.value !== null || t.status !== 'Open' || t.available_slots < 1 || t.booked
}
</script>

<template>
  <h3>
    Browse Treks
  </h3>

  <div class="row g-2 mb-3">
    <div class="col-md-5">
      <input
        v-model="f.q"
        class="form-control"
        placeholder="Search name or location"
      >
    </div>

    <div class="col-md-3">
      <select
        v-model="f.difficulty"
        class="form-select"
      >
        <option value="">Any difficulty</option>
        <option>Easy</option>
        <option>Moderate</option>
        <option>Hard</option>
      </select>
    </div>

    <div class="col-md-4">
      <input
        v-model="f.duration"
        type="number"
        min="1"
        class="form-control"
        placeholder="Max duration (days)"
      >
    </div>
  </div>

  <AsyncState
    :loading="loading"
    :error="error"
    :empty="!shown.length"
    empty-text="No treks match."
  >
    <div class="row g-3">
      <div
        v-for="t in shown"
        :key="t.id"
        class="col-md-4"
      >
        <div class="card h-100">
          <div class="card-body">
            <h5>
              {{ t.name }}
            </h5>

            <p class="text-muted mb-1">
              {{ t.location }} · {{ t.difficulty }} · {{ t.duration }} days
            </p>

            <p class="mb-2">
              {{ t.start_date }} → {{ t.end_date }} · Slots left: <b>{{ t.available_slots }}</b>
            </p>

            <button
              class="btn btn-success btn-sm"
              :disabled="bookDisabled(t)"
              @click="book(t)"
            >
              <span
                v-if="bookingId === t.id"
                class="spinner-border spinner-border-sm me-1"
              ></span>
              {{ bookLabel(t) }}
            </button>
          </div>
        </div>
      </div>
    </div>
  </AsyncState>
</template>
