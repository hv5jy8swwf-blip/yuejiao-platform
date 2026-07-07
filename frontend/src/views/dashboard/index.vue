<template>
  <div class="dashboard">
    <div class="page-header">
      <h1 class="page-title">仪表盘</h1>
      <p class="page-desc">欢迎回来，{{ userStore.userInfo?.real_name || '用户' }}</p>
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
          <div class="stat-trend" v-if="card.trend">
            <span :class="card.trend > 0 ? 'up' : 'down'">
              {{ card.trend > 0 ? '+' : '' }}{{ card.trend }}%
            </span>
          </div>
        </div>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 24px">
      <el-col :xs="24" :md="16">
        <div class="chart-card">
          <div class="card-header">
            <span class="card-title">意向客户转化</span>
            <el-radio-group v-model="chartRange" size="small">
              <el-radio-button value="week">本周</el-radio-button>
              <el-radio-button value="month">本月</el-radio-button>
            </el-radio-group>
          </div>
          <div class="chart-body" v-if="leadStats">
            <div class="mini-stats">
              <div class="mini-stat-item">
                <span class="mini-stat-value">{{ leadStats.total }}</span>
                <span class="mini-stat-label">总线索</span>
              </div>
              <div class="mini-stat-item">
                <span class="mini-stat-value">{{ leadStats.has_contact }}</span>
                <span class="mini-stat-label">已留资</span>
              </div>
              <div class="mini-stat-item">
                <span class="mini-stat-value">{{ conversionRate }}%</span>
                <span class="mini-stat-label">签约率</span>
              </div>
              <div class="mini-stat-item">
                <span class="mini-stat-value">{{ churnRate }}%</span>
                <span class="mini-stat-label">流失率</span>
              </div>
            </div>
            <div class="trend-section">
              <div class="trend-legend">
                <span class="legend-dot new-dot"></span> 新增
                <span class="legend-dot signed-dot" style="margin-left:16px"></span> 签约
                <span class="legend-dot" style="margin-left:16px;width:16px;height:2px;border-radius:1px;background:var(--accent)"></span> 转化率
              </div>
              <div ref="trendChartRef" class="trend-chart"></div>
            </div>
            <div class="funnel-section">
              <div class="funnel-row" v-for="s in statusBreakdown" :key="s.status" @click="goCrm(s.status)">
                <div class="funnel-label">{{ s.status }}</div>
                <div class="funnel-bar-bg">
                  <div class="funnel-bar" :style="{ width: s.pct + '%', background: s.color }"></div>
                </div>
                <div class="funnel-count">{{ s.count }}</div>
                <div class="funnel-pct">{{ s.pct }}%</div>
              </div>
            </div>
          </div>
          <div class="chart-body" v-else>
            <div class="chart-placeholder empty-chart-text">暂无转化数据</div>
          </div>
        </div>
      </el-col>
      <el-col :xs="24" :md="8">
        <div class="quick-card">
          <div class="card-header">
            <span class="card-title">快捷操作</span>
          </div>
          <div class="quick-body">
            <div class="quick-item" v-for="item in quickActions" :key="item.label" @click="item.action()">
              <div class="quick-icon" :style="{ background: item.bg }">
                <el-icon :size="20"><component :is="item.icon" /></el-icon>
              </div>
              <span>{{ item.label }}</span>
            </div>
          </div>
        </div>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 24px">
      <el-col :span="24">
        <div class="activity-card">
          <div class="card-header">
            <span class="card-title">最近动态</span>
            <el-button text type="primary" size="small" @click="router.push('/admin/social/feed')">查看全部</el-button>
          </div>
          <div class="activity-body">
            <div v-if="feedList.length" class="feed-mini-list">
              <div v-for="f in feedList" :key="f.id" class="feed-mini-item">
                <span class="feed-mini-user">{{ f.user?.real_name || '未知' }}：</span>
                <span class="feed-mini-text">{{ f.content.slice(0, 60) }}{{ f.content.length > 60 ? '...' : '' }}</span>
                <span class="feed-mini-time">{{ formatFeedTime(f.create_time) }}</span>
              </div>
            </div>
            <div v-else class="activity-empty">
              <el-empty :image-size="80" description="暂无动态数据">
                <el-button type="primary" size="small" @click="router.push('/admin/social/feed')">浏览社区动态</el-button>
              </el-empty>
            </div>
          </div>
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch, onMounted, onBeforeUnmount, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/store'
import { ChatDotSquare, Avatar, Warning, School, DataBoard, Document } from '@element-plus/icons-vue'
import * as echarts from 'echarts'
import request from '@/api/request'

const router = useRouter()
const userStore = useUserStore()

const chartRange = ref('week')
const leadStats = ref<any>(null)
const trendChartRef = ref<HTMLDivElement | null>(null)
let trendChart: echarts.ECharts | null = null

const statusColors: Record<string, string> = {
  '新增意向': 'var(--primary)',
  '跟进中': 'var(--warning)',
  '已签约': 'var(--success)',
  '已流失': 'var(--danger)',
}

const conversionRate = computed(() => {
  if (!leadStats.value?.by_status?.已签约 || !leadStats.value?.total) return '0.0'
  return ((leadStats.value.by_status.已签约 / leadStats.value.total) * 100).toFixed(1)
})

const churnRate = computed(() => {
  if (!leadStats.value?.by_status?.已流失 || !leadStats.value?.total) return '0.0'
  return ((leadStats.value.by_status.已流失 / leadStats.value.total) * 100).toFixed(1)
})

const statusBreakdown = computed(() => {
  if (!leadStats.value?.by_status || !leadStats.value?.total) return []
  const total = leadStats.value.total
  const order = ['新增意向', '跟进中', '已签约', '已流失']
  return order.filter(s => leadStats.value.by_status[s] != null).map(s => ({
    status: s,
    count: leadStats.value.by_status[s],
    pct: ((leadStats.value.by_status[s] / total) * 100).toFixed(1),
    color: statusColors[s] || 'var(--primary)',
  }))
})

function renderTrendChart() {
  if (!leadStats.value?.daily_trend?.length || !trendChartRef.value) return
  const trend: { date: string; new: number; signed: number }[] = leadStats.value.daily_trend
  const days = chartRange.value === 'week' ? trend.slice(-7) : trend
  const weekdays = ['日', '一', '二', '三', '四', '五', '六']
  const labels = days.map(d => {
    const date = new Date(d.date)
    return chartRange.value === 'week' ? '周' + weekdays[date.getDay()] : (date.getMonth() + 1) + '/' + date.getDate()
  })
  const newData = days.map(d => d.new)
  const signedData = days.map(d => d.signed)
  const convData = days.map(d => d.new > 0 ? +((d.signed / d.new) * 100).toFixed(1) : 0)
  const maxVal = Math.max(...newData.map((v, i) => v + signedData[i]), 1)

  if (!trendChart) trendChart = echarts.init(trendChartRef.value)
  trendChart.setOption({
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
      formatter: function (params: any[]) {
        let tip = `<div style="font-weight:600;margin-bottom:4px">${params[0].axisValue}</div>`
        params.forEach((p: any) => {
          tip += `<div style="display:flex;align-items:center;gap:6px;font-size:13px">
            <span style="display:inline-block;width:8px;height:8px;border-radius:2px;background:${p.color}"></span>
            ${p.seriesName}: <b>${p.value}${p.seriesIndex === 2 ? '%' : ''}</b>
          </div>`
        })
        return tip
      },
    },
    legend: { show: false },
    grid: { left: 44, right: 52, bottom: 20, top: 12 },
    xAxis: {
      type: 'category',
      data: labels,
      axisLine: { lineStyle: { color: 'var(--border-color)' } },
      axisLabel: { color: 'var(--text-muted)', fontSize: 11 },
      axisTick: { show: false },
    },
    yAxis: [
      {
        type: 'value',
        max: maxVal * 1.2,
        splitLine: { lineStyle: { color: 'var(--border-subtle)', type: 'dashed' } },
        axisLabel: { color: 'var(--text-muted)', fontSize: 11 },
        name: '数量',
        nameTextStyle: { color: 'var(--text-muted)', fontSize: 11 },
      },
      {
        type: 'value',
        max: 100,
        splitNumber: 3,
        splitLine: { show: false },
        axisLabel: { color: 'var(--text-muted)', fontSize: 11, formatter: '{value}%' },
        name: '转化率',
        nameTextStyle: { color: 'var(--text-muted)', fontSize: 11 },
      },
    ],
    series: [
      {
        name: '新增',
        type: 'bar',
        data: newData,
        barMaxWidth: 16,
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: '#3B82F6' }, { offset: 1, color: '#1E40AF' },
          ]),
          borderRadius: [4, 4, 0, 0],
        },
      },
      {
        name: '签约',
        type: 'bar',
        data: signedData,
        barMaxWidth: 16,
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: '#34D399' }, { offset: 1, color: '#0D9488' },
          ]),
          borderRadius: [4, 4, 0, 0],
        },
      },
      {
        name: '转化率',
        type: 'line',
        yAxisIndex: 1,
        data: convData,
        smooth: true,
        symbol: 'circle',
        symbolSize: 6,
        lineStyle: { width: 2, color: '#F59E0B' },
        itemStyle: { color: '#F59E0B' },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(245,158,11,0.2)' }, { offset: 1, color: 'rgba(245,158,11,0.02)' },
          ]),
        },
      },
    ],
  })
}

function disposeTrendChart() {
  trendChart?.dispose()
  trendChart = null
}

const statsCards = ref([
  { title: '今日对话', value: 128, icon: ChatDotSquare, gradient: 'linear-gradient(135deg, #1E40AF, #1E3A8A)', glow: 'rgba(30,64,175,0.3)', trend: 12 },
  { title: '意向客户', value: 56, icon: Avatar, gradient: 'linear-gradient(135deg, #0D9488, #0F766E)', glow: 'rgba(13,148,136,0.3)', trend: -3 },
  { title: '待处理工单', value: 12, icon: Warning, gradient: 'linear-gradient(135deg, #D97706, #B45309)', glow: 'rgba(217,119,6,0.3)', trend: null },
  { title: '在读学生', value: 230, icon: School, gradient: 'linear-gradient(135deg, #3B82F6, #2563EB)', glow: 'rgba(59,130,246,0.3)', trend: 5 },
])

const feedList = ref<any[]>([])
const feedLoading = ref(false)
function formatFeedTime(t: string) {
  if (!t) return ''
  const d = new Date(t)
  const now = new Date()
  const diff = Math.floor((now.getTime() - d.getTime()) / 1000)
  if (diff < 60) return '刚刚'
  if (diff < 3600) return `${Math.floor(diff / 60)}分钟前`
  if (diff < 86400) return `${Math.floor(diff / 3600)}小时前`
  return `${Math.floor(diff / 86400)}天前`
}

const isEmployee = userStore.userType === 'EMPLOYEE' || userStore.userType === 'ADMIN'
const quickActions = [
  { label: '客服对话', icon: ChatDotSquare, bg: 'var(--gradient-primary)',       action: () => router.push('/admin/chat/sessions') },
  ...(isEmployee ? [{ label: '客户管理', icon: Avatar, bg: 'var(--gradient-success)', action: () => router.push('/admin/crm/leads') }] : []),
  ...(isEmployee ? [{ label: '提交日报', icon: Document, bg: 'linear-gradient(135deg, #7C3AED 0%, #6D28D9 100%)', action: () => router.push('/admin/employee/daily') }] : []),
  ...(isEmployee ? [{ label: '智能报告', icon: DataBoard, bg: 'linear-gradient(135deg, #8B5CF6 0%, #7C3AED 100%)', action: () => router.push('/admin/reports/list') }] : []),
]

async function fetchFeed() {
  try {
    const res = await request.get('/feed/list', { params: { page: 1, page_size: 5 } })
    feedList.value = res.data.list || []
  } catch { /* ignore */ }
}

async function fetchLeadStats() {
  try {
    const res = await request.get('/crm/leads/stats')
    if (res.data) {
      leadStats.value = res.data
      if (res.data.total != null) {
        statsCards.value[1] = { ...statsCards.value[1], value: res.data.total }
      }
    }
  } catch { /* ignore */ }
}

function goCrm(status: string) {
  router.push('/admin/crm/leads?status=' + encodeURIComponent(status))
}

watch(leadStats, () => nextTick(renderTrendChart))
watch(chartRange, () => nextTick(renderTrendChart))

onMounted(() => {
  if (!userStore.isGuestMode) {
    fetchFeed()
    fetchLeadStats()
  }
})

onBeforeUnmount(disposeTrendChart)
</script>

<style scoped>
.dashboard {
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

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 24px;
  font-weight: 700;
  color: var(--text-primary);
  line-height: 1.2;
  animation: count-up 0.5s ease-out;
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

.stat-trend .up {
  color: var(--success);
  background: rgba(16, 185, 129, 0.1);
}

.stat-trend .down {
  color: var(--danger);
  background: rgba(239, 68, 68, 0.1);
}

.chart-card, .quick-card, .activity-card {
  background: var(--bg-card);
  border-radius: var(--radius);
  border: 1px solid var(--border-color);
  overflow: hidden;
  transition: var(--transition);
}

.chart-card:hover, .quick-card:hover, .activity-card:hover {
  box-shadow: var(--shadow-md);
}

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

:deep(.card-header .el-radio-group .el-radio-button__inner) {
  background: transparent;
  border-color: var(--border-color);
  color: var(--text-muted);
}

:deep(.card-header .el-radio-button__original-radio:checked + .el-radio-button__inner) {
  background: var(--primary);
  border-color: var(--primary);
  color: #fff;
  box-shadow: none;
}

.chart-body, .quick-body, .activity-body {
  padding: 20px;
}

.chart-placeholder {
  height: 240px;
  display: flex;
  align-items: flex-end;
}

.trend-chart {
  width: 100%;
  height: 200px;
}

.mini-stats {
  display: flex;
  gap: 16px;
  margin-bottom: 20px;
  flex-wrap: wrap;
}

.mini-stat-item {
  flex: 1;
  min-width: 80px;
  text-align: center;
  padding: 8px 4px;
  border-radius: var(--radius-sm);
  background: var(--bg-card-hover);
}

.mini-stat-value {
  display: block;
  font-size: 22px;
  font-weight: 700;
  color: var(--text-primary);
  line-height: 1.2;
}

.mini-stat-label {
  font-size: 11px;
  color: var(--text-muted);
  margin-top: 2px;
}

.trend-section {
  margin-bottom: 20px;
}

.trend-legend {
  font-size: 12px;
  color: var(--text-muted);
  margin-bottom: 8px;
}

.legend-dot {
  display: inline-block;
  width: 8px;
  height: 8px;
  border-radius: 2px;
  margin-right: 4px;
  vertical-align: middle;
}

.new-dot { background: var(--primary); }
.signed-dot { background: var(--success); }

.funnel-section {
  border-top: 1px solid var(--border-color);
  padding-top: 16px;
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

.empty-chart-text {
  width: 100%;
  text-align: center;
  color: var(--text-muted);
  font-size: 14px;
  padding: 80px 0;
}

.quick-body {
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

.activity-empty {
  display: flex;
  justify-content: center;
  padding: 20px;
}

.activity-empty :deep(.el-empty__description p) {
  color: var(--text-muted);
}

.feed-mini-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.feed-mini-item {
  display: flex;
  align-items: baseline;
  gap: 6px;
  padding: 8px 12px;
  border-radius: var(--radius-sm);
  background: var(--bg-card-hover);
  transition: var(--transition);
}

.feed-mini-item:hover {
  background: var(--primary-bg);
}

.feed-mini-user {
  font-size: 13px;
  font-weight: 600;
  color: var(--text-primary);
  white-space: nowrap;
}

.feed-mini-text {
  font-size: 13px;
  color: var(--text-secondary);
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.feed-mini-time {
  font-size: 12px;
  color: var(--text-muted);
  white-space: nowrap;
}

@media (max-width: 768px) {
  .dashboard {
    padding: 0;
  }

  .page-title {
    font-size: 22px;
  }

  .stat-card {
    padding: 16px;
  }

  .stat-value {
    font-size: 24px;
  }

  .stat-icon {
    width: 40px;
    height: 40px;
  }

  .chart-card :deep(.el-radio-group) {
    display: flex;
  }

  .chart-body, .quick-body, .activity-body {
    padding: 16px;
  }
}
</style>
