<template>
  <div class="academic-page">
    <div class="page-toolbar">
      <h2 class="page-title">学业中心</h2>
    </div>

    <el-tabs v-model="activeTab" class="academic-tabs">
      <el-tab-pane label="📅 教务日历" name="calendar">
        <div class="section-card">
          <div class="card-toolbar">
            <el-radio-group v-model="calFilter" size="small">
              <el-radio-button value="">全部</el-radio-button>
              <el-radio-button value="课程">课程</el-radio-button>
              <el-radio-button value="考试">考试</el-radio-button>
              <el-radio-button value="作业">作业</el-radio-button>
              <el-radio-button value="活动">活动</el-radio-button>
            </el-radio-group>
            <el-checkbox v-model="showPast" size="small">显示已过期</el-checkbox>
          </div>
          <div v-if="loading && activeTab === 'calendar'" style="padding:40px;text-align:center;color:var(--text-muted)">加载中...</div>
          <div v-else-if="displayCalendar.length === 0" class="empty-state">
            <el-empty :image-size="60" description="暂无教务事项" />
          </div>
          <div v-for="evt in displayCalendar" :key="evt.id" class="cal-row" :class="{ expired: new Date(evt.event_time) < new Date() }">
            <div class="cal-date-box">
              <span class="cal-d">{{ formatDay(evt.event_time) }}</span>
              <span class="cal-m">{{ formatMonth(evt.event_time) }}</span>
            </div>
            <div class="cal-body">
              <span class="cal-title">{{ evt.title }}</span>
              <span class="cal-sub">{{ formatTime(evt.event_time) }}<template v-if="evt.description"> · {{ evt.description }}</template></span>
            </div>
            <span :class="['cal-badge', 'cb-' + evt.type]">{{ evt.type }}</span>
          </div>
        </div>
      </el-tab-pane>

      <el-tab-pane label="📊 成绩查询" name="scores">
        <div class="section-card">
          <div class="card-toolbar">
            <span class="score-summary" v-if="scores.length">
              共 <strong>{{ scores.length }}</strong> 门 ·
              最高 <strong style="color:#34d399">{{ maxScore }}</strong> ·
              最低 <strong style="color:#f87171">{{ minScore }}</strong> ·
              平均 <strong style="color:#60a5fa">{{ avgScore }}</strong>
            </span>
            <span v-else class="score-summary">暂无成绩数据</span>
          </div>
          <div v-if="loading && activeTab === 'scores'" style="padding:40px;text-align:center;color:var(--text-muted)">加载中...</div>
          <div v-else-if="scores.length === 0" class="empty-state">
            <el-empty :image-size="60" description="暂无成绩数据" />
          </div>
          <div v-for="s in scores" :key="s.id" class="score-row">
            <div class="score-body">
              <span class="sc-name">{{ s.course_name }}</span>
              <span class="sc-meta">{{ s.semester || '-' }}<template v-if="s.exam_type"> · {{ s.exam_type }}</template></span>
            </div>
            <div class="score-right">
              <span class="sc-val" :style="{ color: scoreColor(s.score) }">{{ Number(s.score).toFixed(1) }}</span>
              <span class="sc-grade" v-if="s.grade_level" :class="'sg-' + s.grade_level.toLowerCase()">{{ s.grade_level }}</span>
            </div>
          </div>
        </div>
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import request from '@/api/request'

const activeTab = ref('calendar')
const calFilter = ref('')
const showPast = ref(false)
const loading = ref(true)
const calendar = ref<any[]>([])
const scores = ref<any[]>([])

const displayCalendar = computed(() => {
  let items = [...calendar.value]
  if (calFilter.value) items = items.filter((c: any) => c.type === calFilter.value)
  if (!showPast.value) {
    const _now = new Date()
    items = items.filter((c: any) => new Date(c.event_time) >= _now)
  }
  return items
})

const maxScore = computed(() => scores.value.length ? Math.max(...scores.value.map((s: any) => Number(s.score))) : 0)
const minScore = computed(() => scores.value.length ? Math.min(...scores.value.map((s: any) => Number(s.score))) : 0)
const avgScore = computed(() => {
  if (!scores.value.length) return 0
  const sum = scores.value.reduce((a: number, s: any) => a + Number(s.score), 0)
  return (sum / scores.value.length).toFixed(1)
})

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
function scoreColor(s: number) {
  if (s >= 85) return '#34d399'
  if (s >= 70) return '#60a5fa'
  if (s >= 60) return '#fbbf24'
  return '#f87171'
}

async function fetchData() {
  loading.value = true
  try {
    const [calRes, scoreRes] = await Promise.all([
      request.get('/student/academic/calendar'),
      request.get('/student/scores'),
    ])
    calendar.value = ((calRes.data || []) as any[]).sort(
      (a, b) => new Date(a.event_time).getTime() - new Date(b.event_time).getTime()
    )
    scores.value = scoreRes.data || []
  } catch {
    // ignore
  } finally {
    loading.value = false
  }
}

onMounted(fetchData)
</script>

<style scoped>
.academic-page { max-width: 1200px; margin: 0 auto; }
.page-toolbar { display: flex; align-items: center; justify-content: space-between; margin-bottom: 20px; }
.page-title { font-size: 20px; font-weight: 600; color: var(--text-primary); margin: 0; }

.academic-tabs :deep(.el-tabs__item) { color: var(--text-secondary); font-size: 15px; }
.academic-tabs :deep(.el-tabs__item.is-active) { color: var(--primary-light); font-weight: 600; }
.academic-tabs :deep(.el-tabs__active-bar) { background: var(--gradient-primary); }

.section-card { background: var(--bg-card); border-radius: var(--radius); border: 1px solid var(--border-color); overflow: hidden; }
.card-toolbar {
  padding: 12px 18px;
  border-bottom: 1px solid var(--border-color);
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 8px;
}
.card-toolbar :deep(.el-radio-group .el-radio-button__inner) {
  background: transparent;
  border-color: var(--border-color);
  color: var(--text-muted);
  padding: 4px 12px;
  height: auto;
}
.card-toolbar :deep(.el-radio-button__original-radio:checked + .el-radio-button__inner) {
  background: var(--primary);
  border-color: var(--primary);
  color: #fff;
  box-shadow: none;
}

.cal-row {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 14px 18px;
  border-bottom: 1px solid rgba(255,255,255,0.03);
  transition: background 0.2s;
}
.cal-row:last-child { border-bottom: none; }
.cal-row:hover { background: rgba(30,64,175,0.03); }
.cal-row.expired { opacity: 0.5; }
.cal-date-box {
  text-align: center;
  width: 50px;
  padding: 6px 0;
  border-radius: 8px;
  background: rgba(30,64,175,0.06);
  flex-shrink: 0;
}
.cal-d { display: block; font-size: 20px; font-weight: 700; color: var(--text-primary); line-height: 1; }
.cal-m { display: block; font-size: 11px; color: var(--text-muted); margin-top: 1px; }
.cal-body { flex: 1; min-width: 0; }
.cal-title { display: block; font-size: 14px; font-weight: 500; color: var(--text-primary); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.cal-sub { display: block; font-size: 12px; color: var(--text-muted); margin-top: 2px; }
.cal-badge {
  flex-shrink: 0;
  padding: 2px 10px;
  border-radius: 4px;
  font-size: 11px;
  font-weight: 500;
}
.cb-考试 { background: rgba(239,68,68,0.1); color: #DC2626; }
.cb-课程 { background: rgba(59,130,246,0.1); color: #60a5fa; }
.cb-作业 { background: rgba(245,158,11,0.1); color: #D97706; }
.cb-活动 { background: rgba(16,185,129,0.1); color: #0D9488; }

.score-summary { font-size: 13px; color: var(--text-secondary); }
.score-summary strong { color: var(--text-primary); }

.score-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 15px 18px;
  border-bottom: 1px solid rgba(255,255,255,0.03);
  transition: background 0.2s;
}
.score-row:last-child { border-bottom: none; }
.score-row:hover { background: rgba(30,64,175,0.03); }
.score-body { flex: 1; min-width: 0; }
.sc-name { display: block; font-size: 14px; font-weight: 500; color: var(--text-primary); }
.sc-meta { display: block; font-size: 12px; color: var(--text-muted); margin-top: 2px; }
.score-right { text-align: right; flex-shrink: 0; }
.sc-val { font-size: 22px; font-weight: 700; }
.sc-grade {
  display: inline-block;
  padding: 1px 8px;
  border-radius: 4px;
  font-size: 12px;
  margin-left: 8px;
  font-weight: 500;
  vertical-align: middle;
}
.sg-a { background: rgba(16,185,129,0.1); color: #0D9488; }
.sg-b { background: rgba(59,130,246,0.1); color: #60a5fa; }
.sg-c { background: rgba(245,158,11,0.1); color: #D97706; }
.sg-d { background: rgba(239,68,68,0.1); color: #DC2626; }

.empty-state { padding: 32px 0; display: flex; justify-content: center; }
</style>
