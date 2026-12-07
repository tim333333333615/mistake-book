/**
 * 错题列表状态。
 *
 * 模块级 ref：列表页、将来其他页面共享同一份数据。
 */

import { ref } from 'vue'

import { deleteMistake, listMistakes } from '@/services/mistakeApi'

const mistakes = ref([])
const loading = ref(false)
const error = ref('')

export function useMistakes() {
  async function load(filters = {}) {
    loading.value = true
    error.value = ''
    try {
      mistakes.value = await listMistakes(filters)
      return mistakes.value
    } catch (e) {
      error.value = e.message
      throw e
    } finally {
      loading.value = false
    }
  }

  async function remove(id) {
    await deleteMistake(id)
    mistakes.value = mistakes.value.filter((item) => item.id !== id)
  }

  return { mistakes, loading, error, load, remove }
}
