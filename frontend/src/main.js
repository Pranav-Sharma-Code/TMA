// Starting point of the Vue app.
// WHAT: creates the app, loads Bootstrap CSS/JS, adds the router, mounts on <div id="app">.
// WHY : Bootstrap is the only CSS framework allowed; the router switches pages without reloading.
import { createApp } from 'vue'
import 'bootstrap/dist/css/bootstrap.min.css'
import 'bootstrap/dist/js/bootstrap.bundle.min.js'
import App from './App.vue'
import router from './router'

createApp(App).use(router).mount('#app')
