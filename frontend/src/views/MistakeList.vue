<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'

import { useAuth } from '@/composables/useAuth'
import { useMistakes } from '@/composables/useMistakes'

const router = useRouter()
const { user, logout, restore } = useAuth()
const { mistakes, loading, error, load, remove } = useMistakes()

const deletingId = ref(null)

onMounted(async () => {
  await restore()
  await load()
})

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

function formatDate(value) {
  if (!value) return ''
  return new Date(value).toLocaleString('zh-CN', { hour12: false })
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

      <p v-if="error" class="error">{{ error }}</p>
      <p v-else-if="loading" class="hint">加载中…</p>

      <div v-else-if="mistakes.length === 0" class="empty">
        <p>还没有错题。</p>
        <router-link class="add" to="/add">添加第一道错题</router-link>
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
            <span v-for="tag in item.tags" :key="tag">#{{ tag }}</span>
          </div>

          <div class="actions">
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
  margin-bottom: 20px;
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
  color: #2f5496;
  font-size: 13px;
}

.actions {
  display: flex;
  justify-content: flex-end;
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
</style>
