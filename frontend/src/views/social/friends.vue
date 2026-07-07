<template>
  <div class="friends-page">
    <div class="page-header">
      <h1 class="page-title">好友</h1>
      <el-button type="primary" @click="showAddDialog = true">添加好友</el-button>
    </div>

    <el-tabs v-model="activeTab" style="margin-bottom: 16px;">
      <el-tab-pane label="我的好友" name="accepted" />
      <el-tab-pane label="好友申请" name="pending" />
    </el-tabs>

    <div v-loading="loading" class="friend-list">
      <div v-for="f in friends" :key="f.id" class="friend-card">
        <div class="friend-avatar">{{ (f.real_name || f.username)?.[0] }}</div>
        <div class="friend-info">
          <div class="friend-name">{{ f.real_name || f.username }}</div>
          <div class="friend-remark" v-if="f.remark">{{ f.remark }}</div>
        </div>
        <div class="friend-actions">
          <el-button v-if="activeTab === 'accepted'" size="small" class="action-btn" @click="openChat(f)">发消息</el-button>
          <el-button v-if="activeTab === 'pending' && f.status === 'pending'" size="small" type="primary" @click="acceptFriend(f)">同意</el-button>
          <el-button v-if="activeTab === 'pending' && f.status === 'pending'" size="small" @click="rejectFriend(f)">拒绝</el-button>
          <el-button v-if="activeTab === 'accepted'" size="small" text type="danger" @click="removeFriend(f)">删除</el-button>
        </div>
      </div>
      <el-empty v-if="!loading && friends.length === 0" description="暂无好友" />
    </div>

    <el-dialog v-model="showAddDialog" title="添加好友" width="400px">
      <el-form :model="addForm" label-width="80px">
        <el-form-item label="用户ID">
          <el-input-number v-model="addForm.friend_id" :min="1" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="addForm.remark" placeholder="请输入备注（可选）" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showAddDialog = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleAdd">发送申请</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="showChat" :title="'与 ' + (chatFriend?.real_name || chatFriend?.username) + ' 聊天'" width="500px" class="theme-dialog" @close="closeChat">
      <div class="chat-messages" ref="chatRef">
        <div v-for="m in chatMessages" :key="m.id" :class="['chat-msg', m.sender_id === myId ? 'chat-msg-right' : 'chat-msg-left']">
          <div class="chat-bubble">{{ m.content }}</div>
          <div class="chat-time">{{ formatChatTime(m.create_time) }}</div>
        </div>
        <el-empty v-if="!chatMessages.length" description="暂无消息" />
      </div>
      <div class="chat-input-row">
        <el-input v-model="chatText" placeholder="输入消息..." @keydown.enter="sendChatMsg" />
        <el-button type="primary" :loading="chatSending" @click="sendChatMsg">发送</el-button>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, watch, onUnmounted, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import request from '@/api/request'
import { getUserInfo } from '@/utils/auth'

const loading = ref(false)
const friends = ref<any[]>([])
const activeTab = ref('accepted')
const showAddDialog = ref(false)
const submitting = ref(false)
const addForm = ref({ friend_id: 1, remark: '' })

async function fetchFriends() {
  loading.value = true
  try {
    const res = await request.get('/profile/friends', { params: { status: activeTab.value } })
    friends.value = res.data
  } catch { /* ignore */ } finally { loading.value = false }
}

async function handleAdd() {
  if (!addForm.value.friend_id) return
  submitting.value = true
  try {
    await request.post('/friends/request', addForm.value)
    ElMessage.success('好友申请已发送')
    showAddDialog.value = false
    addForm.value = { friend_id: 1, remark: '' }
  } catch (e: any) { ElMessage.error(e.response?.data?.detail || '请求失败') } finally { submitting.value = false }
}

async function acceptFriend(f: any) {
  try {
    await request.post('/friends/accept', { friend_id: f.friend_id })
    ElMessage.success('已同意')
    fetchFriends()
  } catch { /* ignore */ }
}

async function rejectFriend(f: any) {
  try {
    await request.post('/friends/reject', { friend_id: f.friend_id })
    ElMessage.success('已拒绝')
    fetchFriends()
  } catch { /* ignore */ }
}

async function removeFriend(f: any) {
  try {
    await request.delete(`/friends/${f.friend_id}`)
    ElMessage.success('已删除')
    fetchFriends()
  } catch { /* ignore */ }
}

const showChat = ref(false)
const chatFriend = ref<any>(null)
const chatMessages = ref<any[]>([])
const chatText = ref('')
const chatSending = ref(false)
const chatRef = ref<HTMLDivElement | null>(null)
const myId = ref(0)
let chatTimer: ReturnType<typeof setInterval> | null = null

function formatChatTime(t: string) {
  if (!t) return ''
  const d = new Date(t)
  return `${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')} ${String(d.getHours()).padStart(2,'0')}:${String(d.getMinutes()).padStart(2,'0')}`
}

async function openChat(f: any) {
  chatFriend.value = f
  myId.value = getUserInfo()?.id || 0
  showChat.value = true
  await loadChat()
  chatTimer = setInterval(loadChat, 5000)
}

async function loadChat() {
  if (!chatFriend.value) return
  try {
    const res = await request.get(`/messages/conversation/${chatFriend.value.friend_id}`)
    const before = chatMessages.value.length
    chatMessages.value = res.data.list
    if (res.data.list.length > before) {
      nextTick(() => { chatRef.value?.scrollTo({ top: chatRef.value.scrollHeight, behavior: 'smooth' }) })
    }
  } catch { /* ignore */ }
}

async function sendChatMsg() {
  const content = chatText.value.trim()
  if (!content || !chatFriend.value) return
  chatSending.value = true
  try {
    await request.post('/messages/send', { receiver_id: chatFriend.value.friend_id, content })
    chatText.value = ''
    await loadChat()
    nextTick(() => { chatRef.value?.scrollTo({ top: chatRef.value.scrollHeight, behavior: 'smooth' }) })
  } catch { ElMessage.error('发送失败') } finally { chatSending.value = false }
}

function closeChat() {
  showChat.value = false
  if (chatTimer) { clearInterval(chatTimer); chatTimer = null }
  chatMessages.value = []
  chatText.value = ''
}

onUnmounted(() => { if (chatTimer) clearInterval(chatTimer) })

watch(activeTab, fetchFriends)
onMounted(fetchFriends)
</script>

<style scoped>
.friends-page { padding: 24px; max-width: 720px; margin: 0 auto; }
.friend-list { display: flex; flex-direction: column; gap: 10px; }
.friend-card { display: flex; align-items: center; gap: 14px; background: var(--bg-card); padding: 14px 18px; border-radius: 10px; border: 1px solid var(--border-color); }
.friend-avatar { width: 44px; height: 44px; border-radius: 50%; background: linear-gradient(135deg, #1E40AF, #D97706); color: #fff; display: flex; align-items: center; justify-content: center; font-size: 18px; font-weight: 600; flex-shrink: 0; }
.friend-info { flex: 1; min-width: 0; }
.friend-name { font-size: 15px; font-weight: 500; }
.friend-remark { font-size: 13px; color: var(--text-secondary); }
.friend-actions { display: flex; gap: 6px; flex-shrink: 0; }
.action-btn { background: transparent; color: var(--primary); border: 1px solid rgba(30,64,175,0.2); border-radius: 6px; }
.action-btn:hover { background: var(--primary-bg); color: var(--primary); }
.chat-messages { height: 360px; overflow-y: auto; padding: 12px; background: rgba(0,0,0,0.02); border-radius: 8px; margin-bottom: 12px; display: flex; flex-direction: column; gap: 12px; }
.chat-msg { max-width: 70%; display: flex; flex-direction: column; gap: 2px; }
.chat-msg-left { align-self: flex-start; align-items: flex-start; }
.chat-msg-right { align-self: flex-end; align-items: flex-end; }
.chat-bubble { padding: 8px 14px; border-radius: 12px; font-size: 14px; line-height: 1.5; word-break: break-word; }
.chat-msg-left .chat-bubble { background: #fff; border: 1px solid #e8e8e8; color: #333; }
.chat-msg-right .chat-bubble { background: linear-gradient(135deg, #1E40AF, #D97706); color: #fff; }
.chat-time { font-size: 11px; color: #999; }
.chat-input-row { display: flex; gap: 8px; }
</style>
