/** 错题接口：列表、单条、新增、修改、删除。 */

import { apiFetch } from '@/lib/api'

export function listMistakes({ subject, keyword, weekday, day, start, end } = {}) {
  const params = new URLSearchParams()
  if (subject) params.set('subject', subject)
  if (keyword) params.set('keyword', keyword)
  if (weekday) params.set('weekday', weekday)
  if (day) params.set('day', day)
  if (start) params.set('start', start)
  if (end) params.set('end', end)
  const query = params.toString()
  return apiFetch(`/api/mistakes${query ? `?${query}` : ''}`)
}

export function getMistake(id) {
  return apiFetch(`/api/mistakes/${id}`)
}

export function createMistake(payload) {
  return apiFetch('/api/mistakes', { method: 'POST', body: payload })
}

export function updateMistake(id, payload) {
  return apiFetch(`/api/mistakes/${id}`, { method: 'PUT', body: payload })
}

export function deleteMistake(id) {
  return apiFetch(`/api/mistakes/${id}`, { method: 'DELETE' })
}
