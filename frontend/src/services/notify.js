// Pop-up message shown in the top-right corner (rendered once in App.vue).
// WHY: a message at the top of the page is easy to miss after scrolling down to
//      click a button; a fixed toast is always visible.
import { reactive } from 'vue'

export const toast = reactive({ text: '', type: 'success' })
let timer

// notify('Booked!')  or  notify('Something failed', 'danger')
export function notify(text, type = 'success') {
  toast.text = text
  toast.type = type
  clearTimeout(timer)
  timer = setTimeout(() => { toast.text = '' }, type === 'danger' ? 7000 : 4000)
}
