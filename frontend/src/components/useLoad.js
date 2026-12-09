// Reusable "load data from the API" helper (a Vue composable).
// WHAT: gives a page `data`, `loading`, `error` and `reload()` for one GET endpoint.
// WHY : every page loads data the same way; writing it once keeps pages short.
import { ref, onMounted } from 'vue'
import { api } from '../services/api'

// Load GET `path` into `data`. Pages call reload() after changing something.
export function useLoad(path, initial = []) {
  const data = ref(initial)
  const loading = ref(true)
  const error = ref('')

  // Fetch the data again. The spinner shows only on the first load; later
  // reloads (after a button action) update the list in place without blinking.
  async function reload() {
    error.value = ''

    try {
      const endpoint = typeof path === 'function' ? path() : path
      data.value = await api(endpoint)
    } catch (e) {
      error.value = e.message
    } finally {
      loading.value = false
    }
  }

  onMounted(reload)

  return {
    data,
    loading,
    error,
    reload,
  }
}
