// Page routes (URL -> page component).
// WHAT: one route per wireframe screen; `meta.role` says which role may open it.
// WHY : lets the single-page app show the right page for each URL.
// HOW : pages are lazy-loaded (downloaded only when first opened).
import { createRouter, createWebHistory } from 'vue-router'
import { session } from '../services/api'

const v = (n) => () => import(`../views/${n}.vue`)

const routes = [
  { path: '/', redirect: '/login' },
  { path: '/login', component: v('Login') },
  { path: '/register', component: v('Register') },
  // Admin
  { path: '/admin', component: v('AdminDashboard'), meta: { role: 'admin' } },
  { path: '/admin/treks', component: v('AdminTreks'), meta: { role: 'admin' } },
  { path: '/admin/staff', component: v('AdminStaff'), meta: { role: 'admin' } },
  { path: '/admin/users', component: v('AdminUsers'), meta: { role: 'admin' } },
  { path: '/admin/reports', component: v('AdminReports'), meta: { role: 'admin' } },  // Staff
  { path: '/staff', component: v('StaffDashboard'), meta: { role: 'staff' } },
  { path: '/staff/treks/:id', component: v('StaffTrek'), meta: { role: 'staff' } },
  { path: '/staff/profile', component: v('Profile'), meta: { role: 'staff' } },
  // Trekker
  { path: '/user', component: v('UserDashboard'), meta: { role: 'user' } },
  { path: '/user/treks', component: v('BrowseTreks'), meta: { role: 'user' } },
  { path: '/user/history', component: v('History'), meta: { role: 'user' } },
  { path: '/user/profile', component: v('Profile'), meta: { role: 'user' } },
]

const router = createRouter({ history: createWebHistory(), routes })

// UX-only guard. Real access control is enforced by the backend.
router.beforeEach((to) => {
  const need = to.meta.role
  if (need && session.role !== need) return '/login'
})

export default router
