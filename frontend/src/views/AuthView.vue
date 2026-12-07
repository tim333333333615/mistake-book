<script setup>
import { computed, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { useAuth } from '@/composables/useAuth'
import { register } from '@/services/authApi'

const router = useRouter()
const route = useRoute()
const { login, loading, error } = useAuth()

const mode = ref('login') // 'login' | 'register'
const email = ref('')
const password = ref('')
const localError = ref('')

const message = computed(() => localError.value || error.value)

function switchMode(next) {
  mode.value = next
  localError.value = ''
}

async function handleSubmit() {
  localError.value = ''

  const trimmedEmail = email.value.trim()
  if (!trimmedEmail || !password.value) {
    localError.value = '请填写邮箱和密码'
    return
  }
  if (mode.value === 'register' && password.value.length < 6) {
    localError.value = '密码至少 6 位'
    return
  }

  try {
    if (mode.value === 'register') {
      await register(trimmedEmail, password.value)
    }
    await login(trimmedEmail, password.value)

    const raw = typeof route.query.redirect === 'string' ? route.query.redirect : '/'
    const redirect = raw.startsWith('/') ? raw : '/'
    router.push(redirect)
  } catch (e) {
    // 登录/注册失败的提示已经写进 useAuth 的 error，这里兜底
    localError.value = e.message
  }
}
</script>

<template>
  <div class="auth-page">
    <form class="card" @submit.prevent="handleSubmit">
      <h1>错题本</h1>
      <p class="subtitle">记录错题，定期复习</p>

      <div class="tabs">
        <button
          type="button"
          :class="{ active: mode === 'login' }"
          @click="switchMode('login')"
        >
          登录
        </button>
        <button
          type="button"
          :class="{ active: mode === 'register' }"
          @click="switchMode('register')"
        >
          注册
        </button>
      </div>

      <label>
        <span>邮箱</span>
        <input
          v-model="email"
          type="email"
          placeholder="you@example.com"
          autocomplete="username"
        />
      </label>

      <label>
        <span>密码</span>
        <input
          v-model="password"
          type="password"
          placeholder="至少 6 位"
          autocomplete="current-password"
        />
      </label>

      <p v-if="message" class="error">{{ message }}</p>

      <button class="submit" type="submit" :disabled="loading">
        {{ loading ? '请稍候…' : mode === 'login' ? '登录' : '注册并登录' }}
      </button>
    </form>
  </div>
</template>

<style scoped>
.auth-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 24px;
}

.card {
  width: 100%;
  max-width: 380px;
  background: #fff;
  border-radius: 16px;
  padding: 32px;
  box-shadow: 0 20px 40px -20px rgba(31, 41, 55, 0.25);
  display: flex;
  flex-direction: column;
  gap: 14px;
}

h1 {
  margin: 0;
  font-size: 26px;
  color: #1f3864;
}

.subtitle {
  margin: -8px 0 6px;
  color: #6b7280;
  font-size: 14px;
}

.tabs {
  display: flex;
  gap: 8px;
  background: #f1f3f9;
  padding: 4px;
  border-radius: 10px;
}

.tabs button {
  flex: 1;
  border: 0;
  background: transparent;
  padding: 8px 0;
  border-radius: 8px;
  color: #6b7280;
  font-size: 14px;
}

.tabs button.active {
  background: #fff;
  color: #1f3864;
  font-weight: 600;
  box-shadow: 0 2px 6px rgba(31, 41, 55, 0.12);
}

label {
  display: flex;
  flex-direction: column;
  gap: 6px;
  font-size: 14px;
  color: #374151;
}

input {
  border: 1px solid #d6dbe7;
  border-radius: 10px;
  padding: 10px 12px;
  font-size: 15px;
  outline: none;
}

input:focus {
  border-color: #2f5496;
  box-shadow: 0 0 0 3px rgba(47, 84, 150, 0.15);
}

.error {
  margin: 0;
  color: #c0392b;
  font-size: 13px;
}

.submit {
  margin-top: 6px;
  border: 0;
  border-radius: 10px;
  padding: 12px;
  background: #2f5496;
  color: #fff;
  font-size: 15px;
  font-weight: 600;
}

.submit:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

@media (max-width: 480px) {
  .auth-page {
    padding: 16px;
  }

  .card {
    padding: 24px 20px;
  }

  h1 {
    font-size: 22px;
  }
}
</style>