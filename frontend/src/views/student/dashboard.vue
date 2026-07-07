<template>
  <div class="stu-dashboard">
    <div class="page-header">
      <h1 class="page-title">学生首页</h1>
      <p class="page-desc">欢迎回来，{{ userStore.displayName }} 👋</p>
    </div>

    <div v-if="loading" class="loading-skeleton">
      <el-row :gutter="20">
        <el-col :xs="12" :sm="6" v-for="n in 4" :key="n"><div class="skeleton-card"></div></el-col>
      </el-row>
    </div>

    <template v-else>
      <el-row :gutter="16">
        <el-col :xs="12" :sm="6" v-for="(card, idx) in statCards" :key="card.label">
          <div class="stat-card" :style="{ '--card-color': card.color }" @click="card.action">
            <div class="stat-body">
              <div class="stat-value" :style="{ color: card.color }">{{ card.value }}</div>
              <div class="stat-label">{{ card.label }}</div>
            </div>
            <div class="stat-icon" :style="{ background: card.color + '22' }">
              <el-icon :size="20" :color="card.color"><component :is="card.icon" /></el-icon>
            </div>
          </div>
        </el-col>
      </el-row>

      <el-row :gutter="16" style="margin-top: 20px">
        <el-col :xs="24" :md="16">
          <div class="section-card">
            <div class="section-header">
              <span class="section-title">📋 待办提醒</span>
              <span class="section-badge" v-if="todos.length">{{ todos.length }}项</span>
            </div>
            <div class="section-body">
              <div v-if="todos.length === 0" class="empty-state">
                <el-empty :image-size="64" description="暂无待办事项">
                  <el-button type="primary" size="small" @click="router.push('/admin/chat/sessions')">开始 AI 对话</el-button>
                </el-empty>
              </div>
              <div v-for="todo in todos" :key="todo.id" class="todo-item" @click="todo.action">
                <div class="todo-dot" :style="{ background: todo.color }"></div>
                <div class="todo-info">
                  <span class="todo-text">{{ todo.text }}</span>
                  <span class="todo-time">{{ friendlyTime(todo.time) }}</span>
                </div>
                <el-icon class="todo-arrow"><ArrowRight /></el-icon>
              </div>
            </div>
          </div>
        </el-col>
        <el-col :xs="24" :md="8">
          <div class="section-card">
            <div class="section-header">
              <span class="section-title">⚡ 快捷入口</span>
            </div>
            <div class="section-body quick-grid">
              <div v-for="item in quickActions" :key="item.label" class="quick-item" @click="item.action">
                <div class="quick-icon" :style="{ background: item.bg }">
                  <el-icon :size="18"><component :is="item.icon" /></el-icon>
                </div>
                <span class="quick-label">{{ item.label }}</span>
              </div>
            </div>
          </div>
        </el-col>
      </el-row>

      <el-row :gutter="16" style="margin-top: 20px">
        <el-col :span="24">
          <div class="section-card">
            <div class="section-header">
              <span class="section-title">📅 教务日历</span>
              <span class="section-badge" v-if="calendarEvents.length">近{{ calendarEvents.length }}项</span>
            </div>
            <div class="section-body">
              <div v-if="calendarEvents.length === 0" class="empty-state">
                <el-empty :image-size="64" description="暂无教务事项">
                  <el-button type="primary" size="small" @click="router.push('/admin/student/academic')">查看学业中心</el-button>
                </el-empty>
              </div>
              <div v-for="evt in calendarEvents" :key="evt.id" class="cal-item">
                <div class="cal-date-box">
                  <span class="cal-day">{{ formatDay(evt.event_time) }}</span>
                  <span class="cal-month">{{ formatMonth(evt.event_time) }}</span>
                </div>
                <div class="cal-info">
                  <span class="cal-title">{{ evt.title }}</span>
                  <span class="cal-desc">{{ evt.description || evt.type }} · {{ formatTime(evt.event_time) }}</span>
                </div>
                <span class="cal-tag" :class="'cal-' + evt.type">{{ evt.type }}</span>
              </div>
            </div>
          </div>
        </el-col>
      </el-row>
    </template>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/store'
import { ChatDotSquare, Edit, EditPen, DataBoard, ArrowRight, Reading, Timer, Warning, Calendar } from '@element-plus/icons-vue'
import request from '@/api/request'

const router = useRouter()
const userStore = useUserStore()
const loading = ref(true)

const statCards = reactive([
  { label: 'AI对话', value: 0, icon: ChatDotSquare, color: '#1E40AF', action: () => router.push('/admin/chat/sessions') },
  { label: '待审批请假', value: 0, icon: Edit, color: '#D97706', action: () => router.push('/admin/student/leaves') },
  { label: '待处理反馈', value: 0, icon: EditPen, color: '#DC2626', action: () => router.push('/admin/student/feedback') },
  { label: '申请进度', value: '0/0', icon: DataBoard, color: '#0D9488', action: () => router.push('/admin/student/progress') },
])

const todos = ref<any[]>([])
const calendarEvents = ref<any[]>([])

const quickActions = [
  { label: 'AI对话', icon: ChatDotSquare, bg: 'linear-gradient(135deg, #1E40AF, #1E3A8A)', action: () => router.push('/admin/chat/sessions') },
  { label: '请假申请', icon: Edit, bg: 'linear-gradient(135deg, #D97706, #B45309)', action: () => router.push('/admin/student/leaves') },
  { label: '学业中心', icon: Reading, bg: 'linear-gradient(135deg, #3B82F6, #2563EB)', action: () => router.push('/admin/student/academic') },
  { label: '进度追踪', icon: Timer, bg: 'linear-gradient(135deg, #0D9488, #0F766E)', action: () => router.push('/admin/student/progress') },
  { label: '提交反馈', icon: EditPen, bg: 'linear-gradient(135deg, #DC2626, #B91C1C)', action: () => router.push('/admin/student/feedback') },
  { label: '活动报名', icon: Calendar, bg: 'linear-gradient(135deg, #D97706, #B45309)', action: () => router.push('/admin/student/events') },
  { label: '心理关怀', icon: Warning, bg: 'linear-gradient(135deg, #7C3AED, #6D28D9)', action: () => router.push('/admin/student/psych') },
]

function friendlyTime(t: string) {
  if (!t) return ''
  const d = new Date(t)
  const now = new Date()
  const diff = now.getTime() - d.getTime()
  if (diff < 60000) return '刚刚'
  if (diff < 3600000) return Math.floor(diff / 60000) + '分钟前'
  if (diff < 86400000) return Math.floor(diff / 3600000) + '小时前'
  return d.toLocaleDateString('zh-CN', { month: '2-digit', day: '2-digit' })
}

function formatDay(t: string) {
  if (!t) return '--'
  return new Date(t).getDate().toString().padStart(2, '0')
}
function formatMonth(t: string) {
  if (!t) return ''
  return (new Date(t).getMonth() + 1) + '月'
}
function formatTime(t: string) {
  if (!t) return ''
  const d = new Date(t)
  return d.getHours().toString().padStart(2, '0') + ':' + d.getMinutes().toString().padStart(2, '0')
}

async function fetchData() {
  try {
    loading.value = true
    const [leaveRes, feedbackRes, appRes, calRes] = await Promise.all([
      request.get('/student/admin-services').catch(() => ({ data: [] })),
      request.get('/student/feedback').catch(() => ({ data: [] })),
      request.get('/student/applications').catch(() => ({ data: [] })),
      request.get('/student/academic/calendar').catch(() => ({ data: [] })),
    ])
    const leaves: any[] = Array.isArray(leaveRes.data) ? leaveRes.data : []
    const feedbacks: any[] = Array.isArray(feedbackRes.data) ? feedbackRes.data : []
    const apps: any[] = Array.isArray(appRes.data) ? appRes.data : []
    const cals: any[] = Array.isArray(calRes.data) ? calRes.data : []

    statCards[1].value = leaves.filter((l: any) => l.status === '待审批').length
    statCards[2].value = feedbacks.filter((f: any) => f.status === '待处理').length

    // AI对话统计
    const aiChatCount = leaves.reduce((acc: number, l: any) => acc + (l.ai_chat_count || 0), 0)
      + feedbacks.reduce((acc: number, f: any) => acc + (f.ai_chat_count || 0), 0)
    statCards[0].value = aiChatCount > 0 ? aiChatCount : 0

    // 申请进度 — 始终显示 active/total 格式
    const activeApps = apps.filter((a: any) => a.status === '进行中').length
    statCards[3].value = apps.length > 0 ? `${activeApps}/${apps.length}` : '0/0'

    const now = new Date()
    todos.value = [
      ...leaves.filter((l: any) => l.status === '待审批').map((l: any) => ({
        id: 'l-' + l.id, text: '请假待审批：' + l.title, time: l.create_time, color: '#fbbf24',
        action: () => router.push('/admin/student/leaves'),
      })),
      ...feedbacks.filter((f: any) => f.status === '待处理').map((f: any) => ({
        id: 'f-' + f.id, text: '反馈待处理：' + f.title, time: f.create_time, color: '#f87171',
        action: () => router.push('/admin/student/feedback'),
      })),
      ...feedbacks.filter((f: any) => f.status === '已解决' && !f.satisfaction).map((f: any) => ({
        id: 'r-' + f.id, text: '待评价：' + f.title, time: f.create_time, color: '#60a5fa',
        action: () => router.push('/admin/student/feedback'),
      })),
      ...cals.filter((c: any) => new Date(c.event_time) >= now).slice(0, 5).map((c: any) => ({
        id: 'c-' + c.id, text: c.title, time: c.event_time, color: '#34d399',
        action: () => router.push('/admin/student/academic'),
      })),
    ].slice(0, 8)

    calendarEvents.value = cals.filter((c: any) => new Date(c.event_time) >= now).slice(0, 8)
  } catch {
    // ignore
  } finally {
    loading.value = false
  }
}

onMounted(fetchData)
</script>

<style scoped>
.stu-dashboard { max-width: 1200px; margin: 0 auto; }
.page-header { margin-bottom: 20px; }
.page-title { font-size: 26px; font-weight: 700; color: var(--text-primary); margin: 0; }
.page-desc { font-size: 14px; color: var(--text-muted); margin: 4px 0 0; }

.loading-skeleton { padding: 4px 0; }
.skeleton-card {
  height: 88px;
  border-radius: var(--radius);
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  animation: pulse 1.5s ease-in-out infinite;
}
@keyframes pulse {
  0%, 100% { opacity: 0.5; }
  50% { opacity: 0.2; }
}

.stat-card {
  background: var(--bg-card);
  border-radius: var(--radius);
  border: 1px solid var(--border-color);
  padding: 18px 20px;
  display: flex;
  align-items: center;
  gap: 14px;
  cursor: pointer;
  transition: all 0.25s ease;
  position: relative;
  overflow: hidden;
}
.stat-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 3px;
  background: var(--card-color);
}
.stat-card:hover {
  transform: translateY(-3px);
  box-shadow: var(--shadow-md);
}
.stat-body { flex: 1; }
.stat-value { font-size: 24px; font-weight: 700; color: var(--text-primary); line-height: 1.2; }
.stat-label { font-size: 12px; color: var(--text-muted); margin-top: 4px; }
.stat-icon {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  margin-left: 0;
}

.section-card {
  background: var(--bg-card);
  border-radius: var(--radius);
  border: 1px solid var(--border-color);
  overflow: hidden;
  transition: var(--transition);
}
.section-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 14px 18px;
  border-bottom: 1px solid var(--border-color);
}
.section-title {
  font-size: 15px; font-weight: 600; color: var(--text-primary);
  padding-left: 12px; position: relative;
}
.section-title::before {
  content: '';
  position: absolute; left: 0; top: 2px; bottom: 2px; width: 3px;
  background: linear-gradient(180deg, var(--primary), var(--accent));
  border-radius: 2px;
}
.section-badge {
  font-size: 11px;
  padding: 2px 10px;
  border-radius: 10px;
  background: var(--primary-bg);
  color: var(--primary);
  font-weight: 500;
}
.section-body { padding: 6px 12px; }

.todo-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 11px 10px;
  border-radius: 8px;
  cursor: pointer;
  transition: background 0.2s;
  border-bottom: 1px solid rgba(255,255,255,0.03);
}
.todo-item:last-child { border-bottom: none; }
.todo-item:hover { background: var(--primary-bg); }
.todo-dot { width: 7px; height: 7px; border-radius: 50%; flex-shrink: 0; }
.todo-info { flex: 1; min-width: 0; }
.todo-text { display: block; font-size: 14px; color: var(--text-primary); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.todo-time { display: block; font-size: 12px; color: var(--text-muted); margin-top: 1px; }
.todo-arrow { color: var(--text-muted); font-size: 13px; opacity: 0; transition: opacity 0.2s; }
.todo-item:hover .todo-arrow { opacity: 1; }

.quick-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 6px; padding: 6px 0; }
.quick-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 10px;
  border-radius: 10px;
  cursor: pointer;
  transition: all 0.2s;
  color: var(--text-secondary);
}
.quick-item:hover { background: var(--primary-bg); color: var(--text-primary); }
.quick-icon {
  width: 34px; height: 34px;
  border-radius: 9px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  flex-shrink: 0;
}
.quick-label { font-size: 13px; font-weight: 500; }

.cal-item {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 12px 10px;
  border-bottom: 1px solid rgba(255,255,255,0.03);
  transition: background 0.2s;
}
.cal-item:last-child { border-bottom: none; }
.cal-item:hover { background: var(--primary-bg); }
.cal-date-box {
  text-align: center;
  width: 48px;
  padding: 6px 0;
  border-radius: var(--radius);
  background: var(--primary-bg);
  flex-shrink: 0;
}
.cal-day { display: block; font-size: 20px; font-weight: 700; color: var(--text-primary); line-height: 1; }
.cal-month { display: block; font-size: 11px; color: var(--text-muted); margin-top: 1px; }
.cal-info { flex: 1; min-width: 0; }
.cal-title { display: block; font-size: 14px; font-weight: 500; color: var(--text-primary); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.cal-desc { display: block; font-size: 12px; color: var(--text-muted); margin-top: 2px; }
.cal-tag {
  flex-shrink: 0;
  padding: 2px 10px;
  border-radius: 4px;
  font-size: 11px;
  font-weight: 500;
}
.cal-考试 { background: rgba(239,68,68,0.1); color: #DC2626; }
.cal-课程 { background: rgba(59,130,246,0.1); color: #60a5fa; }
.cal-作业 { background: rgba(245,158,11,0.1); color: #D97706; }
.cal-活动 { background: rgba(16,185,129,0.1); color: #0D9488; }

.empty-state { padding: 16px 0; display: flex; justify-content: center; }
</style>
