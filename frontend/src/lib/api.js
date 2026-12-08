/**
 * 统一的请求封装。
 *
 * - BASE：来自 .env.local 的 VITE_API_BASE_URL
 * - token：存 localStorage，放在 Authorization: Bearer 头里
 * - 非 2xx 统一抛异常，页面里 try/catch 即可
 * - 401 时清掉 token 并广播 auth:expired，由 main.js 跳登录页
 */

// 生产环境不配置时用相对路径（同源部署，由后端提供页面）
const BASE = import.meta.env.VITE_API_BASE_URL || ''
const TOKEN_KEY = 'mistake_token'

export function getToken() {
  return localStorage.getItem(TOKEN_KEY)
}

export function setToken(token) {
  localStorage.setItem(TOKEN_KEY, token)
}

export function clearToken() {
  localStorage.removeItem(TOKEN_KEY)
}

/** 把 FastAPI 的错误格式转成能显示的中文 */
function extractError(payload, status) {
  if (payload && typeof payload.detail === 'string') {
    return payload.detail
  }
  if (payload && Array.isArray(payload.detail)) {
    return payload.detail.map((item) => item.msg || '参数错误').join('；')
  }
  return `请求失败（${status}）`
}

/**
 * @param {string} path 例如 '/api/mistakes'
 * @param {object} options
 *   method  'GET' | 'POST' | 'PUT' | 'DELETE'
 *   body    对象（JSON）或字符串（form 模式）
 *   form    true 表示 application/x-www-form-urlencoded
 *   auth    是否带 token，默认 true
 */
export async function apiFetch(path, { method = 'GET', body, form = false, auth = true } = {}) {
  const headers = {}
  let payload

  if (body !== undefined) {
    if (form) {
      headers['Content-Type'] = 'application/x-www-form-urlencoded'
      payload = body
    } else {
      headers['Content-Type'] = 'application/json'
      payload = JSON.stringify(body)
    }
  }

  if (auth) {
    const token = getToken()
    if (token) {
      headers.Authorization = `Bearer ${token}`
    }
  }

  const response = await fetch(`${BASE}${path}`, { method, headers, body: payload })

  if (response.status === 401 && auth) {
    clearToken()
    window.dispatchEvent(new CustomEvent('auth:expired'))
  }

  if (!response.ok) {
    let data = null
    try {
      data = await response.json()
    } catch {
      // 非 JSON 响应（比如 204 之外的错误），保留默认提示
    }
    const error = new Error(extractError(data, response.status))
    error.status = response.status
    throw error
  }

  if (response.status === 204) {
    return null
  }

  return response.json()
}
