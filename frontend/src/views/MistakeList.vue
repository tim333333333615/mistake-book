<script setup>
import { onMounted, onUnmounted, ref, watch } from 'vue'
import { useRouter } from 'vue-router'

import { useAuth } from '@/composables/useAuth'
import { useMistakes } from '@/composables/useMistakes'

const router = useRouter()
const { user, logout, restore } = useAuth()
const { mistakes, loading, error, load, remove } = useMistakes()

const keyword = ref('')
const subject = ref('')
const weekday = ref('')
const day = ref('')
const quick = ref('') // '' | 'today' | 'yesterday' | 'week'
const subjectOptions = ref([])
const deletingId = ref(null)

const WEEKDAYS = [
  { value: 1, label: '周一' },
  { value: 2, label: '周二' },
  { value: 3, label: '周三' },
  { value: 4, label: '周四' },
  { value: 5, label: '周五' },
  { value: 6, label: '周六' },
  { value: 7, label: '周日' },
]

let debounceTimer = null

function localDate(offsetDays = 0) {
  const date = new Date()
  date.setDate(date.getDate() + offsetDays)
  const year = date.getFullYear()
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const dayOfMonth = String(date.getDate()).padStart(2, '0')
  return `${year}-${month}-${dayOfMonth}`
}

function dateRange() {
  if (quick.value === 'today') return { start: localDate(0), end: localDate(0) }
  if (quick.value === 'yesterday') return { start: localDate(-1), end: localDate(-1) }
  if (quick.value === 'week') return { start: localDate(-6), end: localDate(0) }
  if (day.value) return { start: day.value, end: day.value }
  return {}
}

function setQuick(value) {
  quick.value = quick.value === value ? '' : value
  day.value = ''
  refresh()
}

function onDayChange() {
  quick.value = ''
  refresh()
}

function clearTime() {
  quick.value = ''
  day.value = ''
  refresh()
}

async function refresh() {
  try {
    const data = await load({
      keyword: keyword.value.trim() || undefined,
      subject: subject.value || undefined,
      weekday: weekday.value || undefined,
      ...dateRange(),
    })
    // 没有筛选时，顺便更新科目下拉选项
    if (!keyword.value.trim() && !subject.value) {
      subjectOptions.value = [...new Set(data.map((item) => item.subject))].sort()
    }
  } catch {
    // 错误已写进 error，页面会展示
  }
}

watch(keyword, () => {
  clearTimeout(debounceTimer)
  debounceTimer = setTimeout(refresh, 300)
})

watch([subject, weekday], refresh)

onMounted(async () => {
  await restore()
  await refresh()
})

onUnmounted(() => clearTimeout(debounceTimer))

function handleLogout() {
  logout()
  router.push({ name: 'login' })
}

async function handleDelete(item) {
  if (!window.confirm(`确定删除这道题吗？\n\n${item.question}`)) {
    return
  }
  deletingId.value = item.id
  try {
    await remove(item.id)
  } catch (e) {
    window.alert(e.message)
  } finally {
    deletingId.value = null
  }
}

function searchTag(tag) {
  keyword.value = tag
}

function formatDate(value) {
  if (!value) return ''
  const date = new Date(value)
  const weekdayLabel = date.toLocaleDateString('zh-CN', { weekday: 'short' })
  return `${date.toLocaleString('zh-CN', { hour12: false })} · ${weekdayLabel}`
}
</script>

<template>
  <div class="page">
    <header class="bar">
      <strong class="brand">错题本</strong>
      <div class="right">
        <span v-if="user" class="email">{{ user.email }}</span>
        <button class="ghost" @click="handleLogout">退出登录</button>
      </div>
    </header>

    <main class="content">
      <div class="toolbar">
        <h1>我的错题</h1>
        <router-link class="add" to="/add">＋ 新增错题</router-link>
      </div>

      <div class="filters">
        <input
          v-model="keyword"
          class="search"
          type="search"
          placeholder="搜索科目、题目、知识点或标签…"
        />
        <select v-model="subject" class="select">
          <option value="">全部科目</option>
          <option v-for="option in subjectOptions" :key="option" :value="option">
            {{ option }}
          </option>
        </select>
        <select v-model="weekday" class="select">
          <option value="">全部星期</option>
          <option v-for="item in WEEKDAYS" :key="item.value" :value="item.value">
            {{ item.label }}
          </option>
        </select>
        <input v-model="day" class="date" type="date" @change="onDayChange" />
      </div>

      <div class="quick">
        <button
          type="button"
          class="chip"
          :class="{ active: quick === 'today' }"
          @click="setQuick('today')"
        >
          今天
        </button>
        <button
          type="button"
          class="chip"
          :class="{ active: quick === 'yesterday' }"
          @click="setQuick('yesterday')"
        >
          昨天
        </button>
        <button
          type="button"
          class="chip"
          :class="{ active: quick === 'week' }"
          @click="setQuick('week')"
        >
          最近 7 天
        </button>
        <button
          v-if="quick || day"
          type="button"
          class="chip"
          @click="clearTime"
        >
          全部时间
        </button>
      </div>

      <p v-if="error" class="error">{{ error }}</p>
      <p v-else-if="loading" class="hint">加载中…</p>

      <div v-else-if="mistakes.length === 0" class="empty">
        <p v-if="keyword || subject">没有符合条件的错题，换个条件试试。</p>
        <template v-else>
          <p>还没有错题。</p>
          <router-link class="add" to="/add">添加第一道错题</router-link>
        </template>
      </div>

      <div v-else class="list">
        <article v-for="item in mistakes" :key="item.id" class="card">
          <div class="card-top">
            <span class="subject">{{ item.subject }}</span>
            <span v-if="item.topic" class="topic">{{ item.topic }}</span>
            <time class="time">{{ formatDate(item.created_at) }}</time>
          </div>

          <p class="question">{{ item.question }}</p>

          <div v-if="item.tags && item.tags.length" class="tags">
            <button
              v-for="tag in item.tags"
              :key="tag"
              class="tag"
              type="button"
              @click="searchTag(tag)"
            >
              #{{ tag }}
            </button>
          </div>

          <div class="actions">
            <router-link class="edit" :to="`/edit/${item.id}`">编辑</router-link>
            <button
              class="delete"
              :disabled="deletingId === item.id"
              @click="handleDelete(item)"
            >
              {{ deletingId === item.id ? '删除中…' : '删除' }}
            </button>
          </div>
        </article>
      </div>
    </main>
  </div>
</template>

<style scoped>
.page {
  min-height: 100vh;
}

.bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 24px;
  background: #fff;
  border-bottom: 1px solid #e5e9f2;
  position: sticky;
  top: 0;
}

.brand {
  font-size: 18px;
  color: #1f3864;
}

.right {
  display: flex;
  align-items: center;
  gap: 12px;
}

.email {
  color: #6b7280;
  font-size: 14px;
}

.ghost {
  border: 1px solid #d6dbe7;
  background: #fff;
  border-radius: 8px;
  padding: 6px 12px;
  color: #374151;
}

.content {
  max-width: 860px;
  margin: 0 auto;
  padding: 28px 24px 60px;
}

.toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 16px;
}

h1 {
  margin: 0;
  font-size: 22px;
  color: #1f3864;
}

.add {
  background: #2f5496;
  color: #fff;
  text-decoration: none;
  border-radius: 10px;
  padding: 10px 16px;
  font-size: 14px;
}

.filters {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-bottom: 20px;
}

.search {
  flex: 1 1 220px;
  border: 1px solid #d6dbe7;
  border-radius: 10px;
  padding: 10px 12px;
  font-size: 14px;
  outline: none;
}

.search:focus {
  border-color: #2f5496;
  box-shadow: 0 0 0 3px rgba(47, 84, 150, 0.15);
}

.select {
  border: 1px solid #d6dbe7;
  border-radius: 10px;
  padding: 0 10px;
  background: #fff;
  font-size: 14px;
}

.date {
  border: 1px solid #d6dbe7;
  border-radius: 10px;
  padding: 8px 10px;
  background: #fff;
  font-size: 14px;
  outline: none;
}

.quick {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin: -8px 0 20px;
}

.chip {
  border: 1px solid #d6dbe7;
  background: #fff;
  border-radius: 999px;
  padding: 6px 14px;
  font-size: 13px;
  color: #374151;
}

.chip.active {
  background: #2f5496;
  border-color: #2f5496;
  color: #fff;
}

.hint {
  color: #6b7280;
}

.error {
  color: #c0392b;
}

.empty {
  border: 1px dashed #c9d2e3;
  border-radius: 16px;
  padding: 48px 24px;
  text-align: center;
  color: #6b7280;
  background: #fbfcff;
}

.empty .add {
  display: inline-block;
  margin-top: 12px;
}

.list {
  display: grid;
  gap: 14px;
}

.card {
  background: #fff;
  border: 1px solid #e5e9f2;
  border-radius: 14px;
  padding: 18px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.card-top {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
}

.subject {
  background: #edf2fa;
  color: #1f3864;
  border-radius: 6px;
  padding: 2px 8px;
  font-weight: 600;
}

.topic {
  color: #2f5496;
}

.time {
  margin-left: auto;
  color: #9aa3b2;
}

.question {
  margin: 0;
  font-size: 16px;
  line-height: 1.5;
  color: #1f2937;
  white-space: pre-wrap;
  word-break: break-word;
}

.tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.tag {
  border: 0;
  background: #f0f4fb;
  color: #2f5496;
  border-radius: 999px;
  padding: 3px 10px;
  font-size: 13px;
}

.tag:hover {
  background: #e3ecfa;
}

.actions {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}

.edit {
  border: 1px solid #d6dbe7;
  color: #2f5496;
  text-decoration: none;
  border-radius: 8px;
  padding: 6px 12px;
  font-size: 13px;
}

.delete {
  border: 1px solid #f0c4c0;
  background: #fff;
  color: #c0392b;
  border-radius: 8px;
  padding: 6px 12px;
  font-size: 13px;
}

.delete:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

@media (max-width: 640px) {
  .bar {
    padding: 12px 16px;
  }

  .email {
    max-width: 120px;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }

  .content {
    padding: 20px 16px 48px;
  }

  .toolbar {
    gap: 12px;
  }

  .add {
    padding: 8px 12px;
    white-space: nowrap;
  }

  .filters {
    flex-direction: column;
  }

  .search {
    flex: 0 0 auto;
    width: 100%;
  }

  .select {
    padding: 10px;
  }

  .card {
    padding: 14px;
  }

  .time {
    font-size: 12px;
  }

  .actions {
    justify-content: stretch;
  }

  .edit,
  .delete {
    flex: 1;
    text-align: center;
  }
}
</style>
