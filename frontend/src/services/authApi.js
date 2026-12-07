/** 认证相关接口：注册、登录、当前用户。 */

import { apiFetch } from '@/lib/api'

export function register(email, password) {
  return apiFetch('/api/auth/register', {
    method: 'POST',
    body: { email, password },
    auth: false,
  })
}

export function login(email, password) {
  // 后端登录接口收的是 OAuth2 表单，不是 JSON
  const body = new URLSearchParams({ username: email, password }).toString()
  return apiFetch('/api/auth/login', {
    method: 'POST',
    body,
    form: true,
    auth: false,
  })
}

export function me() {
  return apiFetch('/api/auth/me')
}
