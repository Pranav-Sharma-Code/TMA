<script setup>
// Main layout.
// WHAT: top navbar (menu depends on role) + the current page (<router-view>).
// WHY : shared navigation, user name and logout on every page (wireframe).
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { session } from './services/api'

const route = useRoute()
const router = useRouter()
const menus = {
  admin: [['Dashboard', '/admin'], ['Treks', '/admin/treks'], ['Staff', '/admin/staff'], ['Trekkers', '/admin/users'], ['Reports', '/admin/reports']],
  staff: [['Dashboard', '/staff']],
  user: [['Dashboard', '/user'], ['Browse Treks', '/user/treks'], ['History', '/user/history'], ['Profile', '/user/profile']],
}
const role = computed(() => (route.path, session.role))
const links = computed(() => menus[role.value] || [])
const showNav = computed(() => !['/login', '/register'].includes(route.path) && role.value)

// Clear the saved token and go back to the login page.
function logout() { session.clear(); router.push('/login') }
</script>

<template>
  <nav v-if="showNav" class="navbar">
    <div class="container">
      <span class="navbar-brand">TMA</span>
      <div class="navbar-menu">
        <ul class="navbar-nav me-auto">
          <li v-for="[label, to] in links" :key="to" class="nav-item">
            <router-link class="nav-link" :to="to">{{ label }}</router-link>
          </li>
        </ul>
        <span class="navbar-text me-3">{{ session.name }} ({{ role }})</span>
        <button class="btn btn-outline-light btn-sm" @click="logout">Logout</button>
      </div>
    </div>
  </nav>
  <main class="container py-4"><router-view /></main>
</template>
