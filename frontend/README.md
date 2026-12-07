# Frontend - what we use and free resources to learn it

Stack: Vue 3 (`<script setup>`) + Vue Router + our own plain CSS (`src/style.css`), built with Vite. Plain ES6 JavaScript, no TypeScript.
Run: `npm install` then `npm run dev` (http://localhost:5173, API calls to `/api` are proxied to Flask on :5000).

## Where each thing is in this folder
| Topic | File(s) |
|---|---|
| App start-up | `src/main.js`, `src/App.vue` |
| Pages (one per wireframe screen) | `src/views/*.vue` |
| Routes + role guards | `src/router/index.js` |
| Calling the Flask API, token in localStorage | `src/services/api.js` |
| Reusable pieces | `src/components/` (`AsyncState`, `StatusBadge`, `useLoad.js`) |

## What to learn (in this order) and free YouTube search terms
Search the exact phrase on YouTube; the channels listed are free and well known.
Links are given as search terms because video URLs change and I could not verify them.

1. **Modern JavaScript (ES6)** - `const/let`, arrow functions, destructuring, spread, modules, `async/await`, `fetch`.
   Search: `JavaScript ES6 full course` (freeCodeCamp.org, Traversy Media), `JavaScript fetch async await` (Web Dev Simplified).
2. **HTML + CSS basics** - forms, tables, flexbox.
   Search: `HTML CSS crash course` (Traversy Media, freeCodeCamp.org).
3. **Plain CSS** - selectors, box model, flexbox, media queries (all used in `src/style.css`).
   Search: `CSS crash course` (Traversy Media), `CSS flexbox tutorial` (Web Dev Simplified). Docs: https://developer.mozilla.org/docs/Web/CSS
4. **Vue 3 basics** - `ref`, `computed`, `v-if`, `v-for`, `v-model`, `@click`, props, emits.
   Search: `Vue 3 crash course` (Traversy Media), `Vue 3 tutorial for beginners` (The Net Ninja, freeCodeCamp.org). Docs: https://vuejs.org/guide
5. **Vue through CDN (no build tool)** - the brief allows this; Jinja may only be the entry page.
   Search: `Vue 3 CDN tutorial`, `Vue without build step`. Docs: https://vuejs.org/guide/quick-start.html#using-vue-from-cdn
6. **Vue Router** - routes, `router-link`, navigation guards (`meta.role`).
   Search: `Vue Router 4 tutorial` (The Net Ninja, Vue Mastery free lessons). Docs: https://router.vuejs.org
7. **Calling an API from Vue** - `fetch`, headers (`Authorization: Bearer ...`), loading/error states.
   Search: `Vue 3 fetch API`, `JWT authentication explained` (Web Dev Simplified).
8. **Vite** - why it exists, `npm run dev`, proxy.
   Search: `Vite crash course` (Traversy Media, Fireship `Vite in 100 seconds`). Docs: https://vitejs.dev/guide

## Viva reminder
Hiding a button in Vue is NOT security - the Flask API checks the role on every request. The router guards here are only for user experience.
