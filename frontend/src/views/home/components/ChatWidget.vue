<template>
  <div v-if="!minimized" class="chat-widget">
    <div class="chat-header">
      <div class="chat-header-left">
        <div class="chat-avatar">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 2a4 4 0 0 1 4 4v2a4 4 0 0 1-8 0V6a4 4 0 0 1 4-4Z"/><path d="M16 14H8a4 4 0 0 0-4 4v2a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-2a4 4 0 0 0-4-4Z"/></svg>
        </div>
        <div class="chat-header-info">
          <span class="chat-header-name">粤小教 · AI智能助手</span>
          <span class="chat-header-status">
            <span class="status-dot"></span>
            在线
          </span>
        </div>
      </div>
      <div class="chat-header-actions">
        <button class="header-btn" @click="minimized = true">—</button>
      </div>
    </div>
    <div class="chat-messages" ref="messageRef">
      <div v-if="messages.length === 0" class="chat-welcome">
        <div class="welcome-card">
          <p class="welcome-greeting">您好！我是粤小教 👋</p>
          <p class="welcome-desc">我是粤教智能服务平台的AI助手，可以为您提供：</p>
          <div class="quick-questions">
            <button v-for="q in quickQuestions" :key="q" class="quick-btn" @click="sendQuick(q)">{{ q }}</button>
          </div>
        </div>
      </div>
      <div v-for="(msg, i) in messages" :key="i" :class="['msg-row', msg.role]">
        <div v-if="msg.role === 'assistant'" class="msg-avatar">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 2a4 4 0 0 1 4 4v2a4 4 0 0 1-8 0V6a4 4 0 0 1 4-4Z"/><path d="M16 14H8a4 4 0 0 0-4 4v2a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-2a4 4 0 0 0-4-4Z"/></svg>
        </div>
        <div class="msg-bubble">{{ msg.content }}</div>
      </div>
      <div v-if="loading" class="msg-row assistant">
        <div class="msg-avatar">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 2a4 4 0 0 1 4 4v2a4 4 0 0 1-8 0V6a4 4 0 0 1 4-4Z"/><path d="M16 14H8a4 4 0 0 0-4 4v2a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-2a4 4 0 0 0-4-4Z"/></svg>
        </div>
        <div class="msg-bubble typing">
          <span class="dot"></span><span class="dot"></span><span class="dot"></span>
        </div>
      </div>
    </div>
    <div class="chat-input-area">
      <input
        v-model="inputText"
        class="chat-input"
        placeholder="输入您的问题，我来为您解答..."
        @keydown.enter="sendMessage"
        :disabled="loading"
      />
      <button class="send-btn" @click="sendMessage" :disabled="loading">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor"><path d="M22 2 11 13M22 2l-7 20-4-9-9-4 20-7z"/></svg>
      </button>
    </div>
  </div>
  <button v-else class="chat-fab" @click="minimized = false">
    <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 2a4 4 0 0 1 4 4v2a4 4 0 0 1-8 0V6a4 4 0 0 1 4-4Z"/><path d="M16 14H8a4 4 0 0 0-4 4v2a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-2a4 4 0 0 0-4-4Z"/></svg>
  </button>
</template>

<script setup lang="ts">
import { ref, nextTick } from 'vue'
import { publicChat } from '@/api/agent'

const minimized = ref(false)
const inputText = ref('')
const messages = ref<{ role: string; content: string }[]>([])
const sessionId = ref('')
const loading = ref(false)
const messageRef = ref<HTMLElement>()

const quickQuestions = [
  '新加坡留学有哪些项目？',
  '德国双元制怎么申请？',
  '最近有什么活动讲座？',
  '公司介绍和联系方式',
]

function scrollBottom() {
  nextTick(() => {
    const el = messageRef.value
    if (el) el.scrollTop = el.scrollHeight
  })
}

async function sendQuick(q: string) {
  inputText.value = q
  await sendMessage()
}

async function sendMessage() {
  const content = inputText.value.trim()
  if (!content || loading.value) return
  inputText.value = ''
  messages.value.push({ role: 'user', content })
  loading.value = true
  scrollBottom()
  try {
    const res = await publicChat({ content, session_id: sessionId.value || undefined })
    if (!sessionId.value && res.data.session_id) {
      sessionId.value = res.data.session_id
    }
    messages.value.push({ role: 'assistant', content: res.data.content })
  } catch {
    messages.value.push({ role: 'assistant', content: '抱歉，AI服务暂时不可用，请稍后重试。' })
  } finally {
    loading.value = false
    scrollBottom()
  }
}
</script>

<style scoped>
.chat-widget {
  position: fixed;
  bottom: 24px;
  right: 24px;
  width: 380px;
  height: 520px;
  z-index: 1000;
  background: rgba(10, 22, 40, 0.95);
  backdrop-filter: blur(16px);
  border: 1px solid rgba(59, 130, 246, 0.25);
  border-radius: 16px;
  box-shadow: 0 12px 48px rgba(0, 0, 0, 0.5), 0 0 30px rgba(59, 130, 246, 0.15);
  display: flex;
  flex-direction: column;
  overflow: hidden;
  animation: fade-in-up 0.4s ease-out;
}

.chat-header {
  height: 56px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 16px;
  background: linear-gradient(135deg, rgba(59, 130, 246, 0.15), rgba(217, 119, 6, 0.15));
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
  flex-shrink: 0;
}

.chat-header-left {
  display: flex;
  align-items: center;
  gap: 10px;
}

.chat-avatar {
  width: 34px;
  height: 34px;
  border-radius: 50%;
  background: linear-gradient(135deg, #3B82F6, #D97706);
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  flex-shrink: 0;
}

.chat-header-info {
  display: flex;
  flex-direction: column;
}

.chat-header-name {
  font-size: 13px;
  font-weight: 600;
  color: #fff;
  line-height: 1.3;
}

.chat-header-status {
  font-size: 11px;
  color: #94A3B8;
  display: flex;
  align-items: center;
  gap: 4px;
}

.status-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #10b981;
}

.chat-header-actions {
  display: flex;
  gap: 4px;
}

.header-btn {
  width: 28px;
  height: 28px;
  border-radius: 6px;
  border: none;
  background: transparent;
  color: rgba(255, 255, 255, 0.7);
  font-size: 16px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
}

.header-btn:hover {
  background: rgba(255, 255, 255, 0.08);
  color: #fff;
}

.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 12px 16px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.chat-welcome {
  padding: 4px 0;
}

.welcome-card {
  background: rgba(59, 130, 246, 0.08);
  border: 1px solid rgba(59, 130, 246, 0.15);
  border-radius: 12px;
  padding: 16px;
}

.welcome-greeting {
  font-size: 15px;
  font-weight: 600;
  color: #fff;
  margin: 0 0 8px;
}

.welcome-desc {
  font-size: 13px;
  color: #94A3B8;
  margin: 0 0 12px;
  line-height: 1.6;
}

.quick-questions {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.quick-btn {
  background: rgba(255, 255, 255, 0.06);
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 8px;
  padding: 8px 12px;
  color: #CBD5E1;
  font-size: 13px;
  cursor: pointer;
  text-align: left;
  transition: all 0.2s;
}

.quick-btn:hover {
  background: rgba(59, 130, 246, 0.15);
  border-color: rgba(59, 130, 246, 0.3);
  color: #fff;
}

.msg-row {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  max-width: 90%;
}

.msg-row.user {
  align-self: flex-end;
  flex-direction: row-reverse;
}

.msg-avatar {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  background: linear-gradient(135deg, #3B82F6, #D97706);
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  flex-shrink: 0;
  font-size: 12px;
}

.msg-row.user .msg-avatar {
  background: #3B82F6;
}

.msg-bubble {
  padding: 10px 14px;
  border-radius: 12px;
  font-size: 13px;
  line-height: 1.6;
  word-break: break-word;
  white-space: pre-wrap;
}

.msg-row.assistant .msg-bubble {
  background: rgba(255, 255, 255, 0.06);
  border: 1px solid rgba(255, 255, 255, 0.08);
  color: #e2e8f0;
  border-bottom-left-radius: 4px;
}

.msg-row.user .msg-bubble {
  background: linear-gradient(135deg, #3B82F6, #D97706);
  color: #fff;
  border-bottom-right-radius: 4px;
}

.msg-bubble.typing {
  display: flex;
  gap: 4px;
  padding: 14px 18px !important;
}

.msg-bubble.typing .dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #94A3B8;
  animation: typing 1.4s ease-in-out infinite;
}

.msg-bubble.typing .dot:nth-child(2) { animation-delay: 0.2s; }
.msg-bubble.typing .dot:nth-child(3) { animation-delay: 0.4s; }

.chat-input-area {
  padding: 10px 14px;
  display: flex;
  align-items: center;
  gap: 8px;
  flex-shrink: 0;
}

.chat-input {
  flex: 1;
  height: 40px;
  background: rgba(255, 255, 255, 0.06);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 20px;
  padding: 0 16px;
  color: #fff;
  font-size: 13px;
  outline: none;
  transition: all 0.3s;
}

.chat-input::placeholder {
  color: #64748B;
}

.chat-input:focus {
  border-color: #3B82F6;
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.15);
}

.send-btn {
  width: 34px;
  height: 34px;
  border-radius: 50%;
  border: none;
  background: linear-gradient(135deg, #3B82F6, #D97706);
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  flex-shrink: 0;
  transition: all 0.3s;
}

.send-btn:hover {
  transform: scale(1.1);
  box-shadow: 0 0 16px rgba(217, 119, 6, 0.4);
}

.send-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.chat-fab {
  position: fixed;
  bottom: 24px;
  right: 24px;
  width: 56px;
  height: 56px;
  border-radius: 50%;
  border: none;
  background: linear-gradient(135deg, #3B82F6, #D97706);
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  z-index: 1000;
  box-shadow: 0 4px 20px rgba(217, 119, 6, 0.4);
  transition: all 0.3s;
}

.chat-fab:hover {
  transform: scale(1.05);
  box-shadow: 0 6px 28px rgba(217, 119, 6, 0.5);
}
</style>
