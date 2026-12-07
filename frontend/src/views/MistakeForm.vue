<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { createMistake, getMistake, updateMistake } from '@/services/mistakeApi'

const route = useRoute()
const router = useRouter()

const mistakeId = computed(() => (route.params.id ? Number(route.params.id) : null))
const isEdit = computed(() => mistakeId.value !== null)

const form = ref({
  subject: '',
  topic: '',
  question: '',
  wrong_answer: '',
  correct_answer: '',
  note: '',
  tags: '',
})

const loading = ref(false)
const saving = ref(false)
const error = ref('')

onMounted(async () => {
  if (!isEdit.value) {
    return
  }
  loading.value = true
  try {
    const item = await getMistake(mistakeId.value)
    form.value = {
      subject: item.subject,
      topic: item.topic || '',
      question: item.question,
      wrong_answer: item.wrong_answer || '',
      correct_answer: item.correct_answer || '',
      note: item.note || '',
      tags: (item.tags || []).join(', '),
    }
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
})

function splitTags(value) {
  return value
    .split(/[,，]/)
    .map((item) => item.trim())
    .filter(Boolean)
}

async function handleSubmit() {
  error.value = ''

  if (!form.value.subject.trim() || !form.value.question.trim()) {
    error.value = '科目和题目是必填项'
    return
  }

  const payload = {
    subject: form.value.subject.trim(),
    topic: form.value.topic.trim() || null,
    question: form.value.question.trim(),
    wrong_answer: form.value.wrong_answer || null,
    correct_answer: form.value.correct_answer || null,
    note: form.value.note || null,
    tags: splitTags(form.value.tags),
  }

  saving.value = true
  try {
    if (isEdit.value) {
      await updateMistake(mistakeId.value, payload)
    } else {
      await createMistake(payload)
    }
    router.push('/')
  } catch (e) {
    error.value = e.message
  } finally {
    saving.value = false
  }
}
</script>

<template>
  <div class="page">
    <header class="bar">
      <router-link class="back" to="/">← 返回列表</router-link>
      <strong class="brand">{{ isEdit ? '编辑错题' : '新增错题' }}</strong>
      <span class="placeholder"></span>
    </header>

    <p v-if="loading" class="loading">加载中…</p>

    <form v-else class="content" @submit.prevent="handleSubmit">
      <label>
        <span>科目 <em>*</em></span>
        <input v-model="form.subject" type="text" placeholder="数学 / 英语 / 计算机…" />
      </label>

      <label>
        <span>知识点</span>
        <input v-model="form.topic" type="text" placeholder="函数、导数、时态…" />
      </label>

      <label>
        <span>题目 <em>*</em></span>
        <textarea v-model="form.question" rows="4" placeholder="粘贴或输入题目原文"></textarea>
      </label>

      <div class="row">
        <label>
          <span>我的错误答案</span>
          <input v-model="form.wrong_answer" type="text" />
        </label>
        <label>
          <span>正确答案</span>
          <input v-model="form.correct_answer" type="text" />
        </label>
      </div>

      <label>
        <span>反思备注</span>
        <textarea v-model="form.note" rows="2" placeholder="为什么错、下次注意什么"></textarea>
      </label>

      <label>
        <span>标签（用逗号分隔）</span>
        <input v-model="form.tags" type="text" placeholder="导数, 基础" />
      </label>

      <p v-if="error" class="error">{{ error }}</p>

      <div class="actions">
        <router-link class="cancel" to="/">取消</router-link>
        <button class="submit" type="submit" :disabled="saving">
          {{ saving ? '保存中…' : '保存' }}
        </button>
      </div>
    </form>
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
}

.brand {
  color: #1f3864;
}

.back {
  color: #2f5496;
  text-decoration: none;
  font-size: 14px;
}

.placeholder {
  width: 60px;
}

.loading {
  max-width: 720px;
  margin: 40px auto;
  padding: 0 24px;
  color: #6b7280;
}

.content {
  max-width: 720px;
  margin: 28px auto 60px;
  padding: 0 24px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

label {
  display: flex;
  flex-direction: column;
  gap: 6px;
  font-size: 14px;
  color: #374151;
}

em {
  color: #c0392b;
  font-style: normal;
}

input,
textarea {
  border: 1px solid #d6dbe7;
  border-radius: 10px;
  padding: 10px 12px;
  font-size: 15px;
  outline: none;
  resize: vertical;
}

input:focus,
textarea:focus {
  border-color: #2f5496;
  box-shadow: 0 0 0 3px rgba(47, 84, 150, 0.15);
}

.row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 14px;
}

.error {
  margin: 0;
  color: #c0392b;
  font-size: 13px;
}

.actions {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  margin-top: 8px;
}

.cancel {
  color: #6b7280;
  text-decoration: none;
  padding: 11px 16px;
}

.submit {
  border: 0;
  border-radius: 10px;
  padding: 11px 22px;
  background: #2f5496;
  color: #fff;
  font-weight: 600;
}

.submit:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

@media (max-width: 640px) {
  .bar {
    padding: 12px 16px;
  }

  .content {
    margin-top: 20px;
    padding: 0 16px 48px;
  }

  .row {
    grid-template-columns: 1fr;
  }

  .actions {
    justify-content: stretch;
  }

  .cancel,
  .submit {
    flex: 1;
    text-align: center;
  }
}
</style>
