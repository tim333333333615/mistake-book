import { createRouter, createWebHistory } from 'vue-router'

import { getToken } from '@/lib/api'

const routes = [
  {
    path: '/',
    name: 'home',
    component: () => import('@/views/MistakeList.vue'),
  },
  {
    path: '/add',
    name: 'add',
    component: () => import('@/views/MistakeForm.vue'),
  },
  {
    path: '/edit/:id',
    name: 'edit',
    component: () => import('@/views/MistakeForm.vue'),
  },
  {
    path: '/login',
    name: 'login',
    component: () => import('@/views/AuthView.vue'),
    meta: { public: true },
  },
  {
    path: '/:pathMatch(.*)*',
    redirect: '/',
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

// 登录守卫：未登录访问业务页面 → 去登录页，并记住原地址
router.beforeEach((to) => {
  const loggedIn = Boolean(getToken())

  if (!to.meta.public && !loggedIn) {
    return { name: 'login', query: { redirect: to.fullPath } }
  }

  if (to.name === 'login' && loggedIn) {
    return { name: 'home' }
  }

  return true
})

export default router
