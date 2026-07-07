<template>
  <div class="chat-page">
    <div :class="['chat-sidebar', { 'sidebar-open': sidebarOpen }]">
      <div class="sidebar-header">
        <el-input
          v-model="sessionSearch"
          placeholder="搜索对话..."
          clearable
          size="small"
          class="session-search-input"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>
        <el-button class="new-chat-btn" :icon="Plus" @click="createSession" circle />
      </div>
      <div class="session-list">
        <div
          v-for="s in filteredSessions"
          :key="s.session_id"
          :class="['session-item', { active: currentSession?.session_id === s.session_id }]"
          @click="selectSession(s)"
        >
          <div class="session-avatar">
            <el-icon :size="18"><ChatDotSquare /></el-icon>
          </div>
          <div class="session-info">
            <div class="session-title">{{ s.title || '新对话' }}</div>
            <div class="session-preview">{{ s.latest_message || '暂无消息' }}</div>
          </div>
          <div class="session-meta">
            <span class="session-time">{{ formatTime(s.create_time) }}</span>
          </div>
          <el-button
            class="session-del-btn"
            size="small"
            text
            type="danger"
            :icon="Delete"
            @click.stop="deleteSession(s)"
          />
        </div>
        <div v-if="filteredSessions.length === 0" class="session-empty">
          <el-empty :image-size="60" description="暂无会话" />
        </div>
      </div>
    </div>

    <div v-if="sidebarOpen" class="sidebar-backdrop" @click="toggleSidebar" />

    <div class="chat-main">
      <div v-if="currentSession" class="chat-header">
        <div class="chat-header-left">
          <el-button text class="sidebar-toggle-btn" @click="toggleSidebar">
            <el-icon><Operation /></el-icon>
          </el-button>
          <div class="chat-header-agent">
            <div class="chat-header-avatar" :style="{ background: agentGradient }">
              <span>{{ agentIcon }}</span>
            </div>
            <div class="chat-header-info">
              <span class="chat-header-title">{{ agentName }}</span>
              <span v-if="!userStore.isGuestMode" class="chat-header-meta">{{ currentSession.session_id }}</span>
            </div>
          </div>
        </div>
        <div v-if="userStore.availableAgents.length > 1" class="chat-header-right">
          <el-dropdown trigger="click" @command="switchAgent">
            <el-button size="small" class="agent-switch-btn">
              切换助手 <el-icon><ArrowDown /></el-icon>
            </el-button>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item
                  v-for="a in userStore.availableAgents"
                  :key="a.agent_id"
                  :command="a.agent_id"
                  :class="{ 'is-active': userStore.currentAgentId === a.agent_id }"
                >
                  <span class="agent-option">{{ a.icon }} {{ a.name }}</span>
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </div>

      <div class="message-area" ref="messageRef">
        <div
          v-for="(msg, idx) in messages"
          :key="msg.id || idx"
          :class="['message-wrapper', msg.role === 'user' ? 'user' : 'assistant']"
        >
          <div v-if="msg.role === 'assistant'" class="msg-avatar" :style="{ background: agentGradient }">
            <span>{{ agentIcon }}</span>
          </div>
          <div class="message-bubble">
            <div class="message-content">{{ msg.content }}</div>
            <div class="message-time">{{ formatTime(msg.create_time) }}</div>
          </div>
          <div v-if="msg.role === 'user'" class="msg-avatar user-msg-avatar">
            <span>{{ userStore.displayName[0] }}</span>
          </div>
        </div>

        <div v-if="isTyping" class="message-wrapper assistant">
          <div class="msg-avatar" :style="{ background: agentGradient }">
            <span>{{ agentIcon }}</span>
          </div>
          <div class="message-bubble typing-bubble">
            <span class="typing-dot" v-for="n in 3" :key="n" :style="{ animationDelay: (n - 1) * 0.2 + 's' }"></span>
          </div>
        </div>

        <div v-if="messages.length === 0 && !isTyping" class="welcome-hint">
          <div class="welcome-icon" style="background: var(--primary-gradient)">
            <el-icon :size="32" color="#fff"><ChatDotSquare /></el-icon>
          </div>
          <h3 class="welcome-title">管理员助手</h3>
          <p class="welcome-subtitle">AI 智能管理员助手</p>
          <p class="welcome-desc">{{ welcomeMessage }}</p>
          <div class="welcome-questions">
            <span class="welcome-chip" v-for="q in quickQuestions" :key="q" @click="sendQuick(q)">{{ q }}</span>
          </div>
          <div v-if="userStore.isGuestMode && showWelcomeGuide" class="welcome-guide-card">
            <div class="guide-title">💡 试试以下问题：</div>
            <div class="guide-questions">
              <span class="guide-chip" v-for="q in guestQuickQuestions" :key="q" @click="sendQuick(q)">{{ q }}</span>
            </div>
            <el-button text type="primary" size="small" class="guide-dismiss" @click="dismissGuide">知道了，开始对话</el-button>
          </div>
        </div>
      </div>

      <div class="input-area">
        <div v-if="userStore.isGuestMode && !regBannerDismissed" class="reg-banner">
          <span>📌 注册账号可保存对话记录、使用更多功能</span>
          <el-button text type="primary" size="small" @click="goRegister">免费注册</el-button>
          <el-button text size="small" class="reg-banner-close" @click="regBannerDismissed = true">
            <el-icon><Close /></el-icon>
          </el-button>
        </div>
        <div v-if="currentSession" class="input-toolbar">
          <el-icon class="toolbar-icon"><ChatLineSquare /></el-icon>
          <el-icon class="toolbar-icon"><Picture /></el-icon>
          <el-icon class="toolbar-icon"><FolderOpened /></el-icon>
          <el-icon class="toolbar-icon"><Microphone /></el-icon>
        </div>
        <div class="input-wrapper">
          <el-input
            v-model="inputText"
            placeholder="输入您的问题，按 Enter 发送..."
            @keydown.enter.exact.prevent="sendMessage"
            :disabled="isTyping"
            class="chat-input"
          />
          <el-button class="send-btn-inner" :loading="isTyping" @click="sendMessage">
            <el-icon v-if="!isTyping" :size="16" color="#fff"><Promotion /></el-icon>
          </el-button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, nextTick, watch, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { Plus, Promotion, ChatDotSquare, ChatLineSquare, Picture, FolderOpened, Microphone, ArrowDown, Delete, Close, Operation, Search } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { useUserStore } from '@/store'
import request from '@/api/request'
import { getGuestSessions, setGuestSessions, getLastGuestSessionId, setLastGuestSessionId, getGuestWelcomed, setGuestWelcomed, setGuestToken, getToken, isGuest, getGuestToken } from '@/utils/auth'

const router = useRouter()
const userStore = useUserStore()
const sessions = ref<any[]>([])
const messages = ref<any[]>([])
const currentSession = ref<any>(null)
const inputText = ref('')
const messageRef = ref<HTMLElement>()
const isTyping = ref(false)
const sidebarOpen = ref(window.innerWidth >= 768)
const showWelcomeGuide = ref(!getGuestWelcomed())
const regBannerDismissed = ref(false)
const lastSendTime = ref(0)
const GUEST_SEND_INTERVAL = 1000
const sessionSearch = ref('')

const guestQuickQuestions = [
  '💬 留学需要什么条件？',
  '👍 有哪些热门专业推荐？',
  '📅 如何查询课程安排？',
]
const studentQuickQuestions = [
  '📚 帮我查一下这学期的课表',
  '📝 我要请假',
  '🎯 我的留学申请进度',
  '📊 我的成绩',
]
const adminQuickQuestions = [
  '如何添加用户？',
  '角色权限怎么设置？',
  '如何查看系统日志？',
  '知识库怎么配置？',
]
const quickQuestions = computed(() => {
  if (userStore.isGuestMode) return adminQuickQuestions
  if (userStore.userType === 'STUDENT') return studentQuickQuestions
  return adminQuickQuestions
})

const filteredSessions = computed(() => {
  if (!sessionSearch.value) return sessions.value
  const q = sessionSearch.value.toLowerCase()
  return sessions.value.filter((s: any) =>
    (s.title || '').toLowerCase().includes(q)
  )
})

const agentIcon = computed(() => userStore.currentAgent.icon)
const agentName = computed(() => userStore.currentAgent.name)
const agentGradient = computed(() => {
  const g = userStore.currentAgent.gradient
  return `linear-gradient(135deg, ${g.split(',')[0]}, ${g.split(',')[1]})`
})
const welcomeMessage = computed(() => userStore.currentAgent.welcome)

function formatTime(t: string) {
  if (!t) return ''
  const d = new Date(t)
  const now = new Date()
  const pad = (n: number) => String(n).padStart(2, '0')
  const hm = `${pad(d.getHours())}:${pad(d.getMinutes())}`
  if (d.toDateString() === now.toDateString()) {
    return `今天 ${hm}`
  }
  const yesterday = new Date(now)
  yesterday.setDate(yesterday.getDate() - 1)
  if (d.toDateString() === yesterday.toDateString()) {
    return `昨天 ${hm}`
  }
  return `${pad(d.getMonth() + 1)}/${pad(d.getDate())} ${hm}`
}

function scrollToBottom() {
  nextTick(() => {
    const el = messageRef.value
    if (el) el.scrollTop = el.scrollHeight
  })
}

watch(() => messages.value.length, () => {
  scrollToBottom()
})

function toggleSidebar() {
  sidebarOpen.value = !sidebarOpen.value
}

async function deleteSession(s: any) {
  if (userStore.isGuestMode) {
    const updated = getGuestSessions().filter((x: any) => x.session_id !== s.session_id)
    setGuestSessions(updated)
    sessions.value = updated
    if (currentSession.value?.session_id === s.session_id) {
      currentSession.value = sessions.value[0] || null
      messages.value = []
    }
    return
  }
  try {
    await request.delete(`/chat/sessions/${s.session_id}`)
    sessions.value = sessions.value.filter(x => x.session_id !== s.session_id)
    if (currentSession.value?.session_id === s.session_id) {
      currentSession.value = sessions.value[0] || null
      messages.value = currentSession.value
        ? (await request.get(`/chat/sessions/${currentSession.value.session_id}/messages`)).data.list
        : []
    }
    ElMessage.success('已删除')
  } catch { /* ignore */ }
}

async function createSession() {
  const userType = userStore.isGuestMode ? 'GUEST' : userStore.userInfo?.user_type || 'EMPLOYEE'
  const res = await request.post('/chat/sessions', {
    user_type: userType,
    agent_type: userStore.currentAgentId,
  })
  sessions.value.unshift(res.data)
  currentSession.value = res.data
  messages.value = []
  if (res.data.guest_token) {
    setGuestToken(res.data.guest_token)
  }
  if (userStore.isGuestMode) {
    saveGuestSession(res.data)
  }
}

function saveGuestSession(s: any) {
  setLastGuestSessionId(s.session_id)
  const existing = getGuestSessions().filter((x: any) => x.session_id !== s.session_id)
  existing.unshift({ session_id: s.session_id, title: s.title || '新对话', create_time: s.create_time })
  if (existing.length > 20) existing.length = 20
  setGuestSessions(existing)
  sessions.value = existing
}

async function selectSession(s: any) {
  currentSession.value = s
  try {
    const res = await request.get(`/chat/sessions/${s.session_id}/messages`)
    messages.value = res.data.list
  } catch {
    messages.value = []
  }
  if (s.agent_type && s.agent_type !== userStore.currentAgentId) {
    userStore.setCurrentAgent(s.agent_type)
  }
  if (userStore.isGuestMode) {
    setLastGuestSessionId(s.session_id)
  }
}

async function switchAgent(agentId: string) {
  userStore.setCurrentAgent(agentId)
  if (currentSession.value) {
    try {
      await request.put(`/chat/sessions/${currentSession.value.session_id}/agent?agent_type=${agentId}`)
    } catch {}
  }
}

async function sendMessage() {
  const content = inputText.value.trim()
  if (!content || isTyping.value) return

  if (userStore.isGuestMode) {
    const now = Date.now()
    if (now - lastSendTime.value < GUEST_SEND_INTERVAL) {
      ElMessage.warning('请勿频繁发送消息')
      return
    }
    lastSendTime.value = now
  }

  const isNewSession = !currentSession.value
  if (isNewSession) {
    await createSession()
  }

  inputText.value = ''
  const isFirstMsg = messages.value.length === 0
  const tempUserId = Date.now()
  messages.value.push({ role: 'user', content, id: tempUserId, create_time: new Date().toISOString() })

  if (isFirstMsg) {
    const title = content.length > 20 ? content.slice(0, 20) + '...' : content
    currentSession.value.title = title
    const idx = sessions.value.findIndex(s => s.session_id === currentSession.value.session_id)
    if (idx >= 0) {
      sessions.value[idx] = { ...sessions.value[idx], title }
    }
    if (userStore.isGuestMode) {
      const cached = getGuestSessions()
      const ci = cached.findIndex(x => x.session_id === currentSession.value.session_id)
      if (ci >= 0) {
        cached[ci].title = title
        setGuestSessions(cached)
      }
    }
  }

  isTyping.value = true
  const assistantId = Date.now() + 1
  messages.value.push({ role: 'assistant', content: '', id: assistantId, create_time: new Date().toISOString() })

  const headers: Record<string, string> = { 'Content-Type': 'application/json' }
  const token = getToken()
  if (token) {
    headers['Authorization'] = `Bearer ${token}`
  } else if (isGuest()) {
    const guestTok = getGuestToken()
    if (guestTok) {
      headers['X-Guest-Token'] = guestTok
    }
  }

  try {
    const response = await fetch(`/api/v1/chat/sessions/${currentSession.value.session_id}/messages/stream`, {
      method: 'POST', headers, body: JSON.stringify({ content }),
    })
    if (!response.ok) throw new Error()

    const reader = response.body!.getReader()
    const decoder = new TextDecoder()
    let buffer = ''

    while (true) {
      const { done, value } = await reader.read()
      if (done) break
      buffer += decoder.decode(value, { stream: true })
      const events = buffer.split('\n\n')
      buffer = events.pop() || ''

      for (const event of events) {
        const dataMatch = event.match(/^data: (.+)$/m)
        if (!dataMatch) continue
        try {
          const data = JSON.parse(dataMatch[1])
          if (data.type === 'content') {
            const msg = messages.value.find(m => m.id === assistantId)
            if (msg) msg.content += data.content
            scrollToBottom()
          }
        } catch { /* skip malformed */ }
      }
    }
  } catch {
    const msg = messages.value.find(m => m.id === assistantId)
    if (msg) msg.content = '抱歉，AI服务暂时不可用，请稍后重试。'
  } finally {
    isTyping.value = false
  }
}

function sendQuick(text: string) {
  inputText.value = text
  sendMessage()
}

function dismissGuide() {
  showWelcomeGuide.value = false
  setGuestWelcomed()
}

function goRegister() {
  router.push('/register')
}

async function ensureGuestSession() {
  const lastId = getLastGuestSessionId()
  if (lastId) {
    try {
      const res = await request.get(`/chat/sessions/${lastId}`)
      currentSession.value = res.data
      const msgRes = await request.get(`/chat/sessions/${lastId}/messages`)
      messages.value = msgRes.data.list
      const cached = getGuestSessions()
      sessions.value = cached
      return
    } catch {}
  }
  await createSession()
}

onMounted(async () => {
  if (!userStore.isGuestMode) {
    try {
      const res = await request.get('/chat/sessions', { params: { page: 1, page_size: 20 } })
      sessions.value = res.data.list
    } catch {}
  } else {
    const cached = getGuestSessions()
    if (cached.length > 0) {
      sessions.value = cached
    }
    await ensureGuestSession()
  }
  try {
    await userStore.fetchAgents()
  } catch {}
})
</script>

<style scoped>
/* ========== Layout ========== */
.chat-page {
  display: flex;
  height: calc(100vh - 108px);
  gap: 0;
  background: var(--bg-card);
  border-radius: var(--radius);
  border: 1px solid var(--border-color);
  overflow: hidden;
  position: relative;
}

/* ========== Sidebar ========== */
.chat-sidebar {
  width: 280px;
  flex-shrink: 0;
  border-right: 1px solid var(--border-color);
  display: flex;
  flex-direction: column;
  background: var(--bg-card);
  z-index: 10;
  overflow: hidden;
  transition: width 0.3s ease, transform 0.3s ease;
}

.sidebar-header {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px;
  border-bottom: 1px solid var(--border-color);
}

.session-search-input {
  flex: 1;
}
.session-search-input :deep(.el-input__wrapper) {
  background: var(--bg-hover);
  border-radius: var(--radius);
  border: none;
  box-shadow: none !important;
  height: 36px;
}
.session-search-input :deep(.el-input__inner) {
  font-size: 13px;
  color: var(--text-primary);
}
.session-search-input :deep(.el-input__prefix) {
  color: var(--text-tertiary);
}

.new-chat-btn {
  background: var(--primary-gradient);
  color: #fff;
  border: none;
  flex-shrink: 0;
}
.new-chat-btn:hover {
  opacity: 0.9;
}

.close-sidebar-btn {
  color: var(--text-muted);
  display: none;
}

.session-list {
  flex: 1;
  overflow-y: auto;
  padding: 4px 0;
}

.session-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 12px;
  min-height: 64px;
  cursor: pointer;
  transition: var(--transition);
  position: relative;
  border-left: 3px solid transparent;
  margin: 0;
}
.session-item:hover {
  background: var(--bg-page);
}
.session-item.active {
  background: var(--bg-active);
  border-left-color: var(--primary);
}

.session-avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: var(--primary-gradient);
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.session-info {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.session-title {
  font-size: 14px;
  font-weight: 500;
  color: var(--text-primary);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.session-preview {
  font-size: 12px;
  color: var(--text-tertiary);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.session-meta {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 4px;
  flex-shrink: 0;
}

.session-time {
  font-size: 12px;
  color: var(--text-tertiary);
  white-space: nowrap;
}

.session-del-btn {
  flex-shrink: 0;
  opacity: 0;
  transition: opacity 0.2s;
  margin-left: 4px;
}
.session-item:hover .session-del-btn {
  opacity: 1;
}

.session-empty {
  display: flex;
  justify-content: center;
  padding: 40px 0;
}

.sidebar-backdrop {
  display: none;
}

@media (min-width: 769px) {
  .chat-sidebar:not(.sidebar-open) {
    width: 0;
    border-right-color: transparent;
  }
}

/* ========== Chat Main ========== */
.chat-main {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-width: 0;
}

/* ========== Header ========== */
.chat-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 16px;
  border-bottom: 1px solid var(--border-color);
  background: var(--bg-card);
}

.chat-header-left {
  display: flex;
  align-items: center;
  gap: 8px;
}

.sidebar-toggle-btn {
  color: var(--text-secondary);
}

.chat-header-agent {
  display: flex;
  align-items: center;
  gap: 12px;
}

.chat-header-avatar {
  width: 36px;
  height: 36px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
  flex-shrink: 0;
}

.chat-header-info {
  display: flex;
  flex-direction: column;
}

.chat-header-title {
  font-size: 15px;
  font-weight: 600;
  color: var(--text-primary);
}

.chat-header-meta {
  font-size: 11px;
  color: var(--text-muted);
  margin-top: 1px;
}

.agent-switch-btn {
  background: var(--bg-card-hover);
  border: 1px solid var(--border-color);
  color: var(--text-secondary);
}
.agent-switch-btn:hover {
  border-color: var(--primary);
  color: var(--primary-light);
}

.agent-option {
  font-size: 14px;
}

.is-active .agent-option {
  color: var(--primary-light);
  font-weight: 600;
}

/* ========== Message Area ========== */
.message-area {
  flex: 1;
  overflow-y: auto;
  padding: 24px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

/* ---------- Message Bubbles ---------- */
.message-wrapper {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  max-width: 70%;
  animation: fade-in-up 0.3s ease-out;
}

.message-wrapper.user {
  align-self: flex-end;
  flex-direction: row-reverse;
}

.msg-avatar {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  font-size: 14px;
  color: #fff;
}

.user-msg-avatar {
  background: var(--primary-gradient);
  font-size: 13px;
  font-weight: 600;
}

.message-bubble {
  padding: 10px 14px;
  border-radius: 12px;
  position: relative;
}

.message-wrapper.assistant .message-bubble {
  background: var(--bubble-ai);
  color: var(--text-primary);
  border-bottom-left-radius: 4px;
}

.message-wrapper.user .message-bubble {
  background: var(--primary-gradient);
  color: #fff;
  border-bottom-right-radius: 4px;
}

.message-content {
  font-size: 14px;
  line-height: 1.6;
  white-space: pre-wrap;
  word-break: break-word;
}

.message-time {
  font-size: 12px;
  color: var(--text-tertiary);
  opacity: 0.7;
  margin-top: 6px;
}

/* ---------- Typing Indicator ---------- */
.typing-bubble {
  display: flex;
  gap: 4px;
  padding: 14px 18px !important;
  align-items: center;
}

.typing-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--primary);
  animation: typing-bounce 1.4s ease-in-out infinite;
}

.typing-dot:nth-child(2) { animation-delay: 0.2s; }
.typing-dot:nth-child(3) { animation-delay: 0.4s; }

/* ---------- Welcome / Empty State ---------- */
.welcome-hint {
  align-self: center;
  text-align: center;
  padding: 60px 20px;
  color: var(--text-secondary);
  max-width: 480px;
}

.welcome-icon {
  width: 64px;
  height: 64px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 16px;
  animation: float 3s ease-in-out infinite;
}

.welcome-title {
  font-size: 18px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 4px;
}

.welcome-subtitle {
  font-size: 14px;
  color: var(--text-tertiary);
  margin: 0 0 16px;
}

.welcome-desc {
  font-size: 14px;
  color: var(--text-muted);
  margin: 0 auto 20px;
  max-width: 360px;
  line-height: 1.6;
  white-space: pre-wrap;
}

.welcome-questions {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 8px;
}

.welcome-chip {
  padding: 6px 14px;
  border-radius: 16px;
  background: rgba(30, 64, 175, 0.06);
  border: 1px solid rgba(30, 64, 175, 0.12);
  font-size: 12px;
  color: var(--primary);
  cursor: pointer;
  transition: var(--transition);
  white-space: nowrap;
}
.welcome-chip:hover {
  background: rgba(30, 64, 175, 0.12);
  cursor: pointer;
}

.welcome-guide-card {
  margin-top: 24px;
  padding: 20px;
  background: var(--bg-card-hover);
  border: 1px solid var(--border-color);
  border-radius: var(--radius);
  text-align: left;
}
.guide-title {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 12px;
}
.guide-questions {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 12px;
}
.guide-chip {
  padding: 8px 16px;
  border-radius: 20px;
  background: rgba(30, 64, 175, 0.1);
  border: 1px solid rgba(30, 64, 175, 0.2);
  font-size: 13px;
  color: var(--primary-light);
  cursor: pointer;
  transition: var(--transition);
}
.guide-chip:hover {
  background: rgba(30, 64, 175, 0.2);
  border-color: var(--primary-light);
}
.guide-dismiss {
  display: block;
  font-size: 12px;
}

/* ========== Input Area ========== */
.input-area {
  padding: 12px 16px 16px;
  border-top: 1px solid var(--border-color);
  background: var(--bg-card);
}

.reg-banner {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
  margin-bottom: 12px;
  border-radius: var(--radius-sm);
  background: rgba(30, 64, 175, 0.06);
  border: 1px solid rgba(30, 64, 175, 0.15);
  font-size: 13px;
  color: var(--text-secondary);
}
.reg-banner-close {
  margin-left: auto;
  color: var(--text-muted);
}

.input-toolbar {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 8px;
  padding: 0 4px;
}

.toolbar-icon {
  font-size: 16px;
  color: var(--text-tertiary);
  cursor: pointer;
  transition: var(--transition);
}
.toolbar-icon:hover {
  color: var(--primary);
}

.input-wrapper {
  display: flex;
  align-items: center;
  position: relative;
}

.chat-input {
  width: 100%;
}
.chat-input :deep(.el-input__wrapper) {
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-pill);
  box-shadow: none !important;
  height: 48px;
  padding: 0 48px 0 16px;
  transition: var(--transition);
}
.chat-input :deep(.el-input__wrapper:hover) {
  border-color: var(--primary-light);
}
.chat-input :deep(.el-input__wrapper.is-focus) {
  border-color: var(--primary);
  box-shadow: 0 0 0 3px rgba(30, 64, 175, 0.1) !important;
}
.chat-input :deep(.el-input__inner) {
  color: var(--text-primary);
  font-size: 14px;
  height: 48px;
}
.chat-input :deep(.el-input__inner::placeholder) {
  color: var(--text-tertiary);
}

.send-btn-inner {
  position: absolute;
  right: 8px;
  top: 50%;
  transform: translateY(-50%);
  width: 32px;
  height: 32px;
  padding: 0;
  border-radius: 50%;
  background: var(--primary-gradient);
  border: none;
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1;
  transition: var(--transition);
}
.send-btn-inner:hover {
  transform: translateY(-50%) scale(1.05);
  box-shadow: var(--shadow-primary);
}
.send-btn-inner:active {
  transform: translateY(-50%) scale(1);
}
.send-btn-inner.is-loading {
  opacity: 0.4;
}
.send-btn-inner :deep(.el-icon) {
  margin: 0;
}

/* ========== Responsive ========== */
@media (max-width: 768px) {
  .chat-sidebar {
    position: fixed;
    left: 0;
    top: 0;
    bottom: 0;
    width: 280px;
    transform: translateX(-100%);
    box-shadow: 4px 0 24px rgba(0,0,0,0.15);
    border-radius: 0;
    z-index: 100;
  }

  .chat-sidebar.sidebar-open {
    transform: translateX(0);
  }

  .sidebar-backdrop {
    display: block;
    position: fixed;
    inset: 0;
    background: rgba(0,0,0,0.4);
    z-index: 99;
  }

  .close-sidebar-btn {
    display: inline-flex !important;
  }

  .message-wrapper {
    max-width: 90%;
  }

  .message-area {
    padding: 16px;
  }

  .chat-page {
    height: calc(100vh - 60px);
    border-radius: 0;
    border-left: none;
    border-right: none;
  }
}
</style>