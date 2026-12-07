/**
 * 登录状态管理。
 *
 * 模块级 ref：整个应用共享同一份 user/loading/error。
 * 用法：
 *   const { user, login, logout, restore } = useAuth()
 */

import { computed, ref } from 'vue'

import { login as loginApi, me as meApi } from '@/services/authApi'
import { clearToken, getToken, setToken } from '@/lib/api'

const user = ref(null)
const loading = ref(false)
const error = ref('')

export function useAuth() {
  const isLoggedIn = computed(() => Boolean(user.value))

  async function login(email, password) {
    loading.value = true
    error.value = ''
    try {
      const data = await loginApi(email, password)
      setToken(data.access_token)
      user.value = await meApi()
    } catch (e) {
      error.value = e.message
      throw e
    } finally {
      loading.value = false
    }
  }

  function logout() {
    clearToken()
    user.value = null
    error.value = ''
  }

  /** 刷新页面后，用本地 token 恢复登录状态 */
  async function restore() {
    if (!getToken()) {
      return
    }
    try {
      user.value = await meApi()
    } catch {
      clearToken()
      user.value = null
    }
  }

  return { user, loading, error, isLoggedIn, login, logout, restore }
}
