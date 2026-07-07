<template>
  <div class="admin-home">
    <div class="page-header">
      <div class="header-text">
        <h1 class="page-title">{{ greeting }}，{{ userStore.userInfo?.real_name || '管理员' }}</h1>
        <p class="page-desc">今天是 {{ todayStr }}，系统运行正常</p>
      </div>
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
          <div class="stat-trend" v-if="card.trend != null">
            <span :class="card.trend >= 0 ? 'up' : 'down'">
              {{ card.trend >= 0 ? '+' : '' }}{{ card.trend }}
            </span>
          </div>
        </div>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 24px">
      <el-col :xs="24" :md="16">
        <div class="section-card">
          <div class="card-header">
            <span class="card-title">平台概览</span>
          </div>
          <div class="card-body">
            <div v-if="userStats.length" class="overview-grid">
              <div class="overview-item" v-for="s in userStats" :key="s.label">
                <div class="overview-num" :style="{ color: s.color }">{{ s.count }}</div>
                <div class="overview-label">{{ s.label }}</div>
                <div class="overview-bar-bg">
                  <div class="overview-bar" :style="{ width: s.pct + '%', background: s.color }"></div>
                </div>
              </div>
            </div>
            <div v-else class="empty-block">
              <el-empty :image-size="60" description="暂无数据" />
            </div>
          </div>
        </div>
      </el-col>
      <el-col :xs="24" :md="8">
        <div class="section-card">
          <div class="card-header">
            <span class="card-title">快捷操作</span>
          </div>
          <div class="card-body">
            <div class="quick-list">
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

    <el-row :gutter="20" style="margin-top: 24px">
      <el-col :span="24">
        <div class="section-card">
          <div class="card-header">
            <span class="card-title">最近动态</span>
            <el-button text type="primary" size="small" @click="router.push('/admin/social/feed')">查看全部</el-button>
          </div>
          <div class="card-body">
            <div v-if="feedList.length" class="feed-list">
              <div v-for="f in feedList" :key="f.id" class="feed-item">
                <span class="feed-user">{{ f.user?.real_name || '未知' }}：</span>
                <span class="feed-text">{{ f.content.slice(0, 60) }}{{ f.content.length > 60 ? '...' : '' }}</span>
                <span class="feed-time">{{ formatTime(f.create_time) }}</span>
              </div>
            </div>
            <div v-else class="empty-block">
              <el-empty :image-size="60" description="暂无动态" />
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
import { User, UserFilled, Avatar, Monitor, ChatDotSquare, DataBoard, Document } from '@element-plus/icons-vue'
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

const statsCards = ref([
  { title: '总用户数', value: 0, icon: User, gradient: 'linear-gradient(135deg, #1E40AF, #1E3A8A)', glow: 'rgba(30,64,175,0.3)', trend: null },
  { title: '在读学生', value: 0, icon: UserFilled, gradient: 'linear-gradient(135deg, #0D9488, #0F766E)', glow: 'rgba(13,148,136,0.3)', trend: null },
  { title: '员工数', value: 0, icon: Avatar, gradient: 'linear-gradient(135deg, #D97706, #B45309)', glow: 'rgba(217,119,6,0.3)', trend: null },
  { title: '客服Agent', value: 0, icon: Monitor, gradient: 'linear-gradient(135deg, #7C3AED, #6D28D9)', glow: 'rgba(124,58,237,0.3)', trend: null },
])

const userStats = ref<{ label: string; count: number; pct: number; color: string }[]>([])
const feedList = ref<any[]>([])

const quickActions = [
  { label: '系统管理', icon: Monitor, bg: 'var(--gradient-primary)', action: () => router.push('/admin/system/users') },
  { label: '客服对话', icon: ChatDotSquare, bg: 'var(--gradient-success)', action: () => router.push('/admin/chat/sessions') },
  { label: '智能报告', icon: DataBoard, bg: 'linear-gradient(135deg, #8B5CF6, #7C3AED)', action: () => router.push('/admin/reports/list') },
  { label: '提交日报', icon: Document, bg: 'linear-gradient(135deg, #F59E0B, #D97706)', action: () => router.push('/admin/employee/daily') },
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

async function fetchStats() {
  try {
    const res = await request.get('/system/dashboard-stats')
    const d = res.data
    statsCards.value[0].value = d.total_users || 0
    statsCards.value[1].value = d.total_students || 0
    statsCards.value[2].value = d.total_employees || 0
    statsCards.value[3].value = d.agent_count || 0
    const total = d.total_users || 1
    userStats.value = [
      { label: '学生', count: d.total_students || 0, pct: +((d.total_students / total) * 100).toFixed(1), color: 'var(--primary)' },
      { label: '员工', count: d.total_employees || 0, pct: +((d.total_employees / total) * 100).toFixed(1), color: 'var(--warning)' },
      { label: '管理员', count: d.total_admins || 0, pct: +((d.total_admins / total) * 100).toFixed(1), color: 'var(--success)' },
    ]
  } catch { /* ignore */ }
}

async function fetchFeed() {
  try {
    const res = await request.get('/feed/list', { params: { page: 1, page_size: 5 } })
    feedList.value = res.data?.list || []
  } catch { /* ignore */ }
}

onMounted(() => {
  if (!userStore.isGuestMode) {
    fetchStats()
    fetchFeed()
  }
})
</script>

<style scoped>
.admin-home {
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

.stat-trend {
  position: absolute;
  top: 16px;
  right: 16px;
}

.stat-trend span {
  font-size: 12px;
  font-weight: 600;
  padding: 2px 8px;
  border-radius: 4px;
}

.stat-trend .up { color: var(--success); background: rgba(16, 185, 129, 0.1); }
.stat-trend .down { color: var(--danger); background: rgba(239, 68, 68, 0.1); }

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

.overview-grid {
  display: flex;
  gap: 24px;
}

.overview-item {
  flex: 1;
  text-align: center;
}

.overview-num {
  font-size: 32px;
  font-weight: 700;
  line-height: 1.2;
}

.overview-label {
  font-size: 13px;
  color: var(--text-muted);
  margin-top: 4px;
}

.overview-bar-bg {
  margin-top: 12px;
  height: 6px;
  background: var(--bg-card-hover);
  border-radius: 3px;
  overflow: hidden;
}

.overview-bar {
  height: 100%;
  border-radius: 3px;
  transition: width 0.6s ease-out;
}

.quick-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.quick-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px;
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
  width: 40px;
  height: 40px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  flex-shrink: 0;
}

.feed-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.feed-item {
  display: flex;
  align-items: baseline;
  gap: 6px;
  padding: 8px 12px;
  border-radius: var(--radius-sm);
  background: var(--bg-card-hover);
  transition: var(--transition);
}

.feed-item:hover { background: var(--primary-bg); }

.feed-user {
  font-size: 13px;
  font-weight: 600;
  color: var(--text-primary);
  white-space: nowrap;
}

.feed-text {
  font-size: 13px;
  color: var(--text-secondary);
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.feed-time {
  font-size: 12px;
  color: var(--text-muted);
  white-space: nowrap;
}

@media (max-width: 768px) {
  .admin-home { padding: 0; }
  .page-title { font-size: 22px; }
  .stat-card { padding: 16px; }
  .stat-value { font-size: 24px; }
  .stat-icon { width: 40px; height: 40px; }
  .card-body { padding: 16px; }
  .overview-grid { gap: 12px; }
  .overview-num { font-size: 24px; }
}
</style>
