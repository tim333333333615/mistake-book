<script setup>
import { onMounted } from 'vue'
import { useRouter } from 'vue-router'

import { useAuth } from '@/composables/useAuth'

const router = useRouter()
const { user, logout, restore } = useAuth()

onMounted(restore)

function handleLogout() {
  logout()
  router.push({ name: 'login' })
}
</script>

<template>
  <div class="home">
    <header class="bar">
      <strong class="brand">错题本</strong>
      <div class="right">
        <span v-if="user" class="email">{{ user.email }}</span>
        <button class="logout" @click="handleLogout">退出登录</button>
      </div>
    </header>

    <main class="content">
      <p class="ok">✅ 登录成功</p>
      <p class="hint">错题列表将在阶段 4 实现；现在可以先熟悉登录和路由。</p>
    </main>
  </div>
</template>

<style scoped>
.bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 24px;
  background: #fff;
  border-bottom: 1px solid #e5e9f2;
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

.logout {
  border: 1px solid #d6dbe7;
  background: #fff;
  border-radius: 8px;
  padding: 6px 12px;
  color: #374151;
}

.content {
  max-width: 720px;
  margin: 80px auto;
  padding: 0 24px;
}

.ok {
  font-size: 20px;
  color: #2e7d32;
  font-weight: 600;
}

.hint {
  color: #6b7280;
}
</style>
