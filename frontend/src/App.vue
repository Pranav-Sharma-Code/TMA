<script setup>
// Main layout.
// WHAT: top navbar (menu depends on role) + the current page (<router-view>).
// WHY : shared navigation, user name and logout on every page (wireframe).
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { session } from './services/api'
import { toast } from './services/notify'

const route = useRoute()
const router = useRouter()

const menus = {
  admin: [
    ['Dashboard', '/admin'],
    ['Treks', '/admin/treks'],
    ['Staff', '/admin/staff'],
    ['Trekkers', '/admin/users'],
    ['Reports', '/admin/reports'],
  ],
  staff: [
    ['Dashboard', '/staff'],
    ['Profile', '/staff/profile'],
  ],
  user: [
    ['Dashboard', '/user'],
    ['Browse Treks', '/user/treks'],
    ['History', '/user/history'],
    ['Profile', '/user/profile'],
  ],
}

const role = computed(() => {
  // reading route.path here (and throwing it away) makes this recompute
  // on every navigation, since session.role itself is not reactive
  return (route.path, session.role)
})

const links = computed(() => {
  return menus[role.value] || []
})

const showNav = computed(() => {
  const onAuthPage = ['/login', '/register'].includes(route.path)
  return !onAuthPage && role.value
})

// Clear the saved token and go back to the login page.
function logout() {
  session.clear()
  router.push('/login')
}
</script>

<template>
  <nav
    v-if="showNav"
    class="navbar navbar-expand-md navbar-dark bg-success"
  >
    <div class="container">
      <span class="navbar-brand">
        TMA
      </span>

      <button
        class="navbar-toggler"
        data-bs-toggle="collapse"
        data-bs-target="#nav"
      >
        <span class="navbar-toggler-icon"></span>
      </button>

      <div
        id="nav"
        class="collapse navbar-collapse"
      >
        <ul class="navbar-nav me-auto">
          <li
            v-for="[label, to] in links"
            :key="to"
            class="nav-item"
          >
            <router-link
              class="nav-link"
              :to="to"
            >
              {{ label }}
            </router-link>
          </li>
        </ul>

        <span class="navbar-text me-3">
          {{ session.name }} ({{ role }})
        </span>

        <button
          class="btn btn-outline-light btn-sm"
          @click="logout"
        >
          Logout
        </button>
      </div>
    </div>
  </nav>

  <main class="container py-4">
    <router-view />
  </main>

  <div
    v-if="toast.text"
    class="position-fixed top-0 end-0 p-3"
    style="z-index: 1080; max-width: 420px"
  >
    <div
      class="alert shadow mb-0"
      :class="`alert-${toast.type}`"
      role="alert"
    >
      {{ toast.text }}
    </div>
  </div>
</template>
