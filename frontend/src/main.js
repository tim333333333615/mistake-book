import { createApp } from 'vue'

import './style.css'
import App from './App.vue'
import router from './router'

const app = createApp(App)
app.use(router)

// token 失效时（apiFetch 里的 401），统一跳回登录页
window.addEventListener('auth:expired', () => {
  const current = router.currentRoute.value
  if (current.name !== 'login') {
    router.push({ name: 'login', query: { redirect: current.fullPath } })
  }
})

app.mount('#app')
