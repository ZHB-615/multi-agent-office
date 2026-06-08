<template>
  <div class="chat-container">
    <el-card style="height: 100%">
      <template #header>
        <span style="font-size: 18px; font-weight: 600">💬 AI 办公助手</span>
      </template>
      <div class="messages" ref="messagesContainer">
        <div v-for="(msg, i) in messages" :key="i" :class="['msg', msg.role]">
          <div class="bubble">{{ msg.content }}</div>
        </div>
        <div v-if="loading" class="msg system">
          <div class="bubble">思考中…</div>
        </div>
      </div>
      <div class="input-area">
        <el-input
          v-model="inputText"
          placeholder="说说你想做什么…"
          @keyup.enter="sendMessage"
          size="large"
        />
        <el-button type="primary" @click="sendMessage" size="large" style="margin-left: 10px">发送</el-button>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, nextTick, watch } from 'vue'
import { useUserStore } from '../stores/user'
import axios from 'axios'

const userStore = useUserStore()
const messages = ref([
  { role: 'system', content: '👋 你好！我是 OfficeMate 办公助手，你可以直接对我说：\n- "研发部都有谁？"\n- "我下周五请年假"\n- "给李四安排写周报"\n- "查一下年假制度"' }
])
const inputText = ref('')
const loading = ref(false)
const messagesContainer = ref(null)

const scrollToBottom = () => {
  nextTick(() => {
    if (messagesContainer.value) {
      messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
    }
  })
}

const sendMessage = async () => {
  const msg = inputText.value.trim()
  if (!msg || loading.value) return
  messages.value.push({ role: 'user', content: msg })
  inputText.value = ''
  scrollToBottom()
  loading.value = true
  try {
    const res = await axios.post('/api/chat', { message: msg })
    messages.value.push({ role: 'system', content: res.data.reply })
  } catch (e) {
    messages.value.push({ role: 'system', content: '❌ 网络错误，请检查后端。' })
  } finally {
    loading.value = false
    scrollToBottom()
  }
}

watch(messages, scrollToBottom, { deep: true })
</script>

<style scoped>
.chat-container { height: calc(100vh - 80px); }
.messages { height: calc(100% - 100px); overflow-y: auto; padding: 10px; }
.msg { margin-bottom: 12px; display: flex; }
.msg.user { justify-content: flex-end; }
.msg .bubble { max-width: 80%; padding: 10px 14px; border-radius: 18px; line-height: 1.5; white-space: pre-wrap; }
.msg.system .bubble { background: #e2e8f0; color: #1a202c; }
.msg.user .bubble { background: #2b6cb0; color: white; }
.input-area { display: flex; margin-top: 10px; }
</style>