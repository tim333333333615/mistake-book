<script setup>
import { onMounted, ref } from 'vue'

const status = ref('测试中…')
const detail = ref('')

onMounted(async () => {
  try {
    const base = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'
    const res = await fetch(`${base}/api/health`)
    const data = await res.json()
    if (data.status === 'ok') {
      status.value = '✅ 后端连接成功（跨域正常）'
      detail.value = `GET ${base}/api/health → ${JSON.stringify(data)}`
    } else {
      status.value = '⚠️ 返回内容异常'
      detail.value = JSON.stringify(data)
    }
  } catch (e) {
    status.value = '❌ 连接失败'
    detail.value = e.message
  }
})
</script>

<template>
  <!-- 2.4 跨域测试页，阶段 3 会被正式页面替换 -->
  <main style="max-width: 720px; margin: 80px auto; padding: 0 24px; font-family: sans-serif">
    <h2 style="margin-bottom: 16px">前后端联调测试（任务 2.4）</h2>
    <p style="font-size: 18px">{{ status }}</p>
    <p style="color: #666; word-break: break-all">{{ detail }}</p>
  </main>
</template>
