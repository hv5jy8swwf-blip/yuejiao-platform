<template>
  <div class="teacher-home">
    <div class="page-header">
      <h1 class="page-title">{{ greeting }}，{{ userStore.userInfo?.real_name || '老师' }}</h1>
      <p class="page-desc" v-if="pendingSummary">{{ pendingSummary }}</p>
      <p class="page-desc" v-else>{{ todayStr }}，祝工作顺利</p>
    </div>

    <el-row :gutter="20">
      <el-col :xs="12" :sm="12" :md="6" v-for="card in statsCards" :key="card.title">
        <div class="stat-card" :style="{ '--card-gradient': card.gradient, '--card-glow': card.glow }">
          <div class="stat-icon">
            <el-icon :size="24"><component :is="card.icon" /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ card.value }}</div>
            <div class="stat-label">{{ card.title }}</div>
          </div>
          <el-icon class="stat-arrow" :size="16" v-if="card.path" @click.stop="router.push(card.path)"><ArrowRight /></el-icon>
        </div>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 24px">
      <el-col :xs="24" :md="14">
        <div class="section-card">
          <div class="card-header">
            <span class="card-title">我的线索</span>
            <el-button text type="primary" size="small" @click="router.push('/admin/crm/leads')">查看全部</el-button>
          </div>
          <div class="card-body">
            <div v-if="leadBreakdown.length" class="funnel-section">
              <div class="funnel-row" v-for="s in leadBreakdown" :key="s.status" @click="router.push('/admin/crm/leads?status=' + encodeURIComponent(s.status))">
                <div class="funnel-label">{{ s.status }}</div>
                <div class="funnel-bar-bg">
                  <div class="funnel-bar" :style="{ width: s.pct + '%', background: s.color }"></div>
                </div>
                <div class="funnel-count">{{ s.count }}</div>
                <div class="funnel-pct">{{ s.pct }}%</div>
              </div>
            </div>
            <div v-else class="empty-block">
              <el-empty :image-size="60" description="暂无线索数据" />
            </div>
          </div>
        </div>
      </el-col>
      <el-col :xs="24" :md="10">
        <div class="section-card">
          <div class="card-header">
            <span class="card-title">待办事项</span>
          </div>
          <div class="card-body">
            <div v-if="pendingTasks.length" class="task-list">
              <div v-for="(task, idx) in pendingTasks" :key="idx" class="task-item" @click="task.action()">
                <div class="task-dot" :style="{ background: task.color }"></div>
                <div class="task-content">
                  <span class="task-text">{{ task.text }}</span>
                  <span class="task-count" v-if="task.count">共 {{ task.count }} 项</span>
                </div>
                <el-icon class="task-arrow"><ArrowRight /></el-icon>
              </div>
            </div>
            <div v-else class="empty-block">
              <el-empty :image-size="60" description="暂无待办事项" />
            </div>
          </div>
        </div>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 24px">
      <el-col :xs="24" :md="12">
        <div class="section-card">
          <div class="card-header">
            <span class="card-title">心理预警</span>
            <el-button text type="primary" size="small" @click="router.push('/admin/student/psych')">查看全部</el-button>
          </div>
          <div class="card-body">
            <div v-if="alerts.length" class="alert-list">
              <div v-for="alert in alerts.slice(0, 4)" :key="alert.id" class="alert-item" :class="'risk-' + (alert.risk_level || 'low')">
                <div class="alert-icon">
                  <el-icon :size="16"><WarningFilled /></el-icon>
                </div>
                <div class="alert-info">
                  <span class="alert-name">{{ alert.student_name || '未知' }}</span>
                  <el-tag :type="alert.risk_level === 'high' ? 'danger' : alert.risk_level === 'medium' ? 'warning' : 'info'" size="small" effect="plain">
                    {{ alert.risk_level === 'high' ? '高风险' : alert.risk_level === 'medium' ? '关注' : '正常' }}
                  </el-tag>
                </div>
                <span class="alert-time">{{ formatTime(alert.create_time) }}</span>
              </div>
            </div>
            <div v-else class="empty-block">
              <el-empty :image-size="60" description="暂无预警" />
            </div>
          </div>
        </div>
      </el-col>
      <el-col :xs="24" :md="12">
        <div class="section-card">
          <div class="card-header">
            <span class="card-title">快捷操作</span>
          </div>
          <div class="card-body">
            <div class="quick-grid">
              <div class="quick-item" v-for="item in quickActions" :key="item.label" @click="item.action()">
                <div class="quick-icon" :style="{ background: item.bg }">
                  <el-icon :size="20"><component :is="item.icon" /></el-icon>
                </div>
                <span>{{ item.label }}</span>
              </div>
            </div>
          </div>
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/store'
import { Avatar, ChatDotSquare, Document, WarningFilled, ArrowRight, Edit, ChatDotSquare as FeedbackIcon } from '@element-plus/icons-vue'
import request from '@/api/request'

const router = useRouter()
const userStore = useUserStore()

const greeting = computed(() => {
  const h = new Date().getHours()
  if (h < 6) return '夜深了'
  if (h < 9) return '早上好'
  if (h < 12) return '上午好'
  if (h < 14) return '中午好'
  if (h < 18) return '下午好'
  return '晚上好'
})

const todayStr = computed(() => {
  const d = new Date()
  const week = ['日', '一', '二', '三', '四', '五', '六']
  return `${d.getFullYear()}年${d.getMonth() + 1}月${d.getDate()}日 星期${week[d.getDay()]}`
})

const statusColors: Record<string, string> = {
  '新增意向': 'var(--primary)',
  '跟进中': 'var(--warning)',
  '已签约': 'var(--success)',
  '已流失': 'var(--danger)',
}

const statsCards = ref([
  { title: '我的线索', value: 0, icon: Avatar, gradient: 'linear-gradient(135deg, #3B82F6, #2563EB)', glow: 'rgba(59,130,246,0.3)', path: '/admin/crm/leads' },
  { title: '待审批请假', value: 0, icon: Edit, gradient: 'linear-gradient(135deg, #D97706, #B45309)', glow: 'rgba(217,119,6,0.3)', path: '/admin/student/leaves' },
  { title: '待处理反馈', value: 0, icon: FeedbackIcon, gradient: 'linear-gradient(135deg, #0D9488, #0F766E)', glow: 'rgba(13,148,136,0.3)', path: '/admin/student/feedback' },
  { title: '未读消息', value: 0, icon: ChatDotSquare, gradient: 'linear-gradient(135deg, #7C3AED, #6D28D9)', glow: 'rgba(124,58,237,0.3)', path: null },
])

const leadBreakdown = ref<{ status: string; count: number; pct: number; color: string }[]>([])
const alerts = ref<any[]>([])
const pendingTasks = ref<{ text: string; count: number; color: string; action: () => void }[]>([])
const pendingSummary = ref('')

const quickActions = [
  { label: '客服对话', icon: ChatDotSquare, bg: 'var(--gradient-primary)', action: () => router.push('/admin/chat/sessions') },
  { label: '客户管理', icon: Avatar, bg: 'var(--gradient-success)', action: () => router.push('/admin/crm/leads') },
  { label: '提交日报', icon: Document, bg: 'linear-gradient(135deg, #F59E0B, #D97706)', action: () => router.push('/admin/employee/daily') },
  { label: '投诉反馈', icon: FeedbackIcon, bg: 'linear-gradient(135deg, #EF4444, #DC2626)', action: () => router.push('/admin/student/feedback') },
]

function formatTime(t: string) {
  if (!t) return ''
  const d = new Date(t)
  const diff = Math.floor((Date.now() - d.getTime()) / 1000)
  if (diff < 60) return '刚刚'
  if (diff < 3600) return `${Math.floor(diff / 60)}分钟前`
  if (diff < 86400) return `${Math.floor(diff / 3600)}小时前`
  return `${Math.floor(diff / 86400)}天前`
}

let leadTotal = 0

async function fetchLeadStats() {
  try {
    const res = await request.get('/crm/leads/stats', { params: { mine: true } })
    leadTotal = res.data?.total || 0
    statsCards.value[0].value = leadTotal
    if (res.data?.by_status) {
      const bs = res.data.by_status
      const total = res.data.total || 1
      const order = ['新增意向', '跟进中', '已签约', '已流失']
      leadBreakdown.value = order.filter(s => bs[s] != null).map(s => ({
        status: s,
        count: bs[s],
        pct: +((bs[s] / total) * 100).toFixed(1),
        color: statusColors[s] || 'var(--primary)',
      }))
    }
  } catch { /* ignore */ }
}

async function fetchPendingLeaves() {
  try {
    const res = await request.get('/student/admin-services', { params: { all: true } })
    const list = res.data?.list || res.data || []
    const pending = list.filter((s: any) => s.status === 'pending' || s.status === '待审批')
    statsCards.value[1].value = pending.length
    return pending.length
  } catch { return 0 }
}

async function fetchPendingFeedback() {
  try {
    const res = await request.get('/student/feedback', { params: { all: true } })
    const list = res.data?.list || res.data || []
    const unhandled = list.filter((s: any) => s.status === 'unhandled' || s.status === '待处理')
    statsCards.value[2].value = unhandled.length
    return unhandled.length
  } catch { return 0 }
}

async function fetchUnreadMessages() {
  try {
    const res = await request.get('/messages/unread-count')
    statsCards.value[3].value = res.data?.count || res.data?.unread_count || 0
    return statsCards.value[3].value
  } catch { return 0 }
}

async function fetchAlerts() {
  try {
    const res = await request.get('/student/psych/alerts', { params: { page: 1, page_size: 10 } })
    alerts.value = res.data?.list || res.data || []
  } catch { /* ignore */ }
}

async function fetchAll() {
  await Promise.all([
    fetchLeadStats(),
    fetchPendingLeaves(),
    fetchPendingFeedback(),
    fetchUnreadMessages(),
    fetchAlerts(),
  ]).then(([_, __, leavesCount, feedbackCount]) => {
    const tasks: { text: string; count: number; color: string; action: () => void }[] = []
    if (leavesCount > 0) {
      tasks.push({ text: '请假待审批', count: leavesCount, color: 'var(--warning)', action: () => router.push('/admin/student/leaves') })
    }
    if (feedbackCount > 0) {
      tasks.push({ text: '反馈待处理', count: feedbackCount, color: 'var(--danger)', action: () => router.push('/admin/student/feedback') })
    }
    if (leadTotal > 0) {
      tasks.push({ text: '线索待跟进', count: 0, color: 'var(--primary)', action: () => router.push('/admin/crm/leads') })
    }
    pendingTasks.value = tasks

    const parts: string[] = []
    if (leavesCount > 0) parts.push(`请假审批 ${leavesCount}`)
    if (feedbackCount > 0) parts.push(`投诉反馈 ${feedbackCount}`)
    if (parts.length) {
      pendingSummary.value = `今日待处理：${parts.join(' | ')}`
    } else {
      pendingSummary.value = ''
    }
  })
}

onMounted(() => {
  if (!userStore.isGuestMode) {
    fetchAll()
  }
})
</script>

<style scoped>
.teacher-home {
  max-width: 1200px;
  margin: 0 auto;
}

.page-header {
  margin-bottom: 24px;
}

.page-title {
  font-size: 28px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0;
}

.page-desc {
  font-size: 14px;
  color: var(--text-muted);
  margin: 4px 0 0;
}

.stat-card {
  position: relative;
  padding: 24px;
  border-radius: var(--radius);
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  display: flex;
  align-items: flex-start;
  gap: 16px;
  overflow: hidden;
  transition: var(--transition);
  cursor: default;
}

.stat-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 32px var(--card-glow);
}

.stat-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 3px;
  background: var(--card-gradient);
}

.stat-icon {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: var(--card-gradient);
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  flex-shrink: 0;
}

.stat-info { flex: 1; }

.stat-value {
  font-size: 24px;
  font-weight: 700;
  color: var(--text-primary);
  line-height: 1.2;
}

.stat-label {
  font-size: 12px;
  color: var(--text-muted);
  margin-top: 4px;
}

.stat-arrow {
  position: absolute;
  top: 16px;
  right: 16px;
  color: var(--text-muted);
  cursor: pointer;
  transition: var(--transition);
}

.stat-card:hover .stat-arrow {
  color: var(--primary);
  transform: translateX(2px);
}

.section-card {
  background: var(--bg-card);
  border-radius: var(--radius);
  border: 1px solid var(--border-color);
  overflow: hidden;
  transition: var(--transition);
}

.section-card:hover { box-shadow: var(--shadow-md); }

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 20px;
  border-bottom: 1px solid var(--border-color);
}

.card-title {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  padding-left: 12px;
  position: relative;
}

.card-title::before {
  content: '';
  position: absolute;
  left: 0;
  top: 2px;
  bottom: 2px;
  width: 3px;
  background: linear-gradient(180deg, var(--primary), var(--accent));
  border-radius: 2px;
}

.card-body { padding: 20px; }

.empty-block {
  display: flex;
  justify-content: center;
  padding: 20px;
}

.funnel-section {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.funnel-row {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 0;
  cursor: pointer;
  transition: var(--transition);
  border-radius: var(--radius-sm);
}

.funnel-row:hover {
  background: var(--primary-bg);
  transform: translateX(4px);
}

.funnel-label {
  width: 56px;
  font-size: 12px;
  color: var(--text-secondary);
  flex-shrink: 0;
}

.funnel-bar-bg {
  flex: 1;
  height: 20px;
  background: var(--bg-card-hover);
  border-radius: 4px;
  overflow: hidden;
}

.funnel-bar {
  height: 100%;
  border-radius: 4px;
  transition: width 0.6s ease-out;
}

.funnel-count {
  width: 32px;
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
  text-align: right;
}

.funnel-pct {
  width: 48px;
  font-size: 12px;
  color: var(--text-muted);
  text-align: right;
}

.task-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.task-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px;
  border-radius: var(--radius-sm);
  cursor: pointer;
  transition: var(--transition);
  background: var(--bg-card-hover);
}

.task-item:hover {
  background: var(--primary-bg);
  transform: translateX(4px);
}

.task-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  flex-shrink: 0;
}

.task-content {
  flex: 1;
  display: flex;
  align-items: center;
  gap: 8px;
}

.task-text {
  font-size: 14px;
  font-weight: 500;
  color: var(--text-primary);
}

.task-count {
  font-size: 12px;
  color: var(--text-muted);
  background: var(--bg-card);
  padding: 1px 8px;
  border-radius: 10px;
}

.task-arrow {
  color: var(--text-muted);
  flex-shrink: 0;
}

.task-item:hover .task-arrow {
  color: var(--primary);
}

.alert-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.alert-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 12px;
  border-radius: var(--radius-sm);
  background: var(--bg-card-hover);
  cursor: pointer;
  transition: var(--transition);
}

.alert-item:hover { background: var(--primary-bg); }

.alert-item.risk-high { border-left: 3px solid var(--danger); }
.alert-item.risk-medium { border-left: 3px solid var(--warning); }
.alert-item.risk-low { border-left: 3px solid var(--success); }

.alert-icon {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.risk-high .alert-icon { background: rgba(239,68,68,0.1); color: var(--danger); }
.risk-medium .alert-icon { background: rgba(217,119,6,0.1); color: var(--warning); }
.risk-low .alert-icon { background: rgba(16,185,129,0.1); color: var(--success); }

.alert-info {
  flex: 1;
  display: flex;
  align-items: center;
  gap: 8px;
}

.alert-name {
  font-size: 13px;
  font-weight: 600;
  color: var(--text-primary);
}

.alert-time {
  font-size: 12px;
  color: var(--text-muted);
  white-space: nowrap;
}

.quick-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 8px;
}

.quick-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 14px 12px;
  border-radius: var(--radius-sm);
  cursor: pointer;
  transition: var(--transition);
  color: var(--text-secondary);
}

.quick-item:hover {
  background: var(--primary-bg);
  color: var(--text-primary);
  transform: translateX(4px);
}

.quick-icon {
  width: 36px;
  height: 36px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  flex-shrink: 0;
}

@media (max-width: 768px) {
  .teacher-home { padding: 0; }
  .page-title { font-size: 22px; }
  .stat-card { padding: 16px; }
  .stat-value { font-size: 24px; }
  .stat-icon { width: 40px; height: 40px; }
  .card-body { padding: 16px; }
  .quick-grid { grid-template-columns: 1fr; }
}
</style>
