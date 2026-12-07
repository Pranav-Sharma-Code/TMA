// Starting point of the Vue app.
// WHAT: creates the app, loads our CSS, adds the router, mounts on <div id="app">.
// WHY : style.css is our own plain CSS (no framework); the router switches pages without reloading.
import { createApp } from 'vue'
import './style.css'
import App from './App.vue'
import router from './router'

createApp(App).use(router).mount('#app')
