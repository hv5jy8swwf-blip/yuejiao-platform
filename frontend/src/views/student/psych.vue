<template>
  <div class="psych-page">
    <div class="page-toolbar">
      <h2 class="page-title">心理关怀</h2>
      <div class="toolbar-right" v-if="!isEmployee">
        <el-button type="primary" :icon="Plus" @click="showAppointment = true">预约咨询</el-button>
      </div>
    </div>

    <div v-if="!isEmployee" class="profile-card">
      <div class="profile-header">我的心理状态</div>
      <div class="profile-body">
        <div class="profile-item">
          <span class="profile-label">情绪评分</span>
          <span class="profile-value" :style="{ color: getScoreColor(profile.emotion_score) }">{{ profile.emotion_score }}</span>
        </div>
        <div class="profile-item">
          <span class="profile-label">风险等级</span>
          <span :class="['risk-tag', getRiskClass(profile.risk_level)]">{{ profile.risk_level }}</span>
        </div>
        <div class="profile-item">
          <span class="profile-label">交互次数</span>
          <span class="profile-value">{{ profile.total_interaction_count }}</span>
        </div>
        <div class="profile-item">
          <span class="profile-label">情绪标签</span>
          <span class="profile-value">{{ profile.latest_emotion_tag || '暂无数据' }}</span>
        </div>
      </div>
    </div>

    <div class="feedback-section" style="margin-top: 20px">
      <div class="section-header">情绪反馈评分</div>
      <el-tabs v-model="activeFeedbackTab" style="padding: 0 20px 20px">
        <el-tab-pane label="教师评分" name="teacher" v-if="isEmployee">
          <el-form :model="teacherForm" label-width="80px" style="max-width: 500px">
            <el-form-item label="选择学生" required>
              <el-select v-model="teacherForm.student_id" filterable remote
                         :remote-method="searchStudents" :loading="searchLoading"
                         placeholder="搜索学生姓名/学号" style="width: 100%">
                <el-option v-for="s in studentOptions" :key="s.id"
                           :label="s.real_name + ' (' + s.student_no + ')'" :value="s.id" />
              </el-select>
            </el-form-item>
            <el-form-item label="情绪评分" required>
              <div class="score-slider-wrap">
                <el-slider v-model="teacherForm.emotion_score" :min="0" :max="100" show-input style="width: 100%" />
                <span class="score-badge" :style="{ background: getScoreColor(teacherForm.emotion_score) }">{{ teacherForm.emotion_score }}</span>
              </div>
            </el-form-item>
            <el-form-item label="情绪标签">
              <el-select v-model="teacherForm.emotion_tag" allow-create filterable clearable placeholder="输入或选择标签" style="width: 100%">
                <el-option label="开心" value="开心" />
                <el-option label="平静" value="平静" />
                <el-option label="焦虑" value="焦虑" />
                <el-option label="沮丧" value="沮丧" />
                <el-option label="压力" value="压力" />
                <el-option label="愤怒" value="愤怒" />
                <el-option label="疲惫" value="疲惫" />
                <el-option label="期待" value="期待" />
              </el-select>
            </el-form-item>
            <el-form-item label="备注">
              <el-input v-model="teacherForm.remark" type="textarea" :rows="2" placeholder="补充说明（可选）" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="submitTeacherFeedback" :loading="teacherLoading">提交评分</el-button>
            </el-form-item>
          </el-form>
        </el-tab-pane>

        <el-tab-pane label="学生自评" name="self" v-if="!isEmployee">
          <div class="self-assessment-wrap">
            <div class="emoji-picker">
              <div v-for="e in emojis" :key="e.value"
                   :class="['emoji-item', { active: selfForm.emotion_score === e.score }]"
                   @click="selectEmoji(e)">
                <span class="emoji-icon">{{ e.icon }}</span>
                <span class="emoji-label">{{ e.label }}</span>
              </div>
            </div>
            <el-form :model="selfForm" label-width="80px" style="max-width: 500px; margin-top: 16px">
              <el-form-item label="评分">
                <el-slider v-model="selfForm.emotion_score" :min="0" :max="100" show-input style="width: 100%" />
              </el-form-item>
              <el-form-item label="心情描述">
                <el-input v-model="selfForm.remark" type="textarea" :rows="2" placeholder="简单描述你的心情（可选）" />
              </el-form-item>
              <el-form-item>
                <el-button type="primary" @click="submitSelfAssessment" :loading="selfLoading">提交自评</el-button>
              </el-form-item>
            </el-form>
          </div>
        </el-tab-pane>

        <el-tab-pane label="AI分析" name="ai">
          <div style="max-width: 600px">
            <el-input v-model="aiText" type="textarea" :rows="4"
                      placeholder="请输入学生聊天记录、反馈内容或其他文本，AI将自动分析情绪状态..." />
            <div style="margin-top: 12px; display: flex; align-items: center; gap: 12px">
              <el-form-item label="学生" v-if="isEmployee" label-width="50px" style="margin-bottom: 0; flex: 1">
                <el-select v-model="aiStudentId" filterable remote
                           :remote-method="searchStudents" :loading="searchLoading"
                           placeholder="选择学生（可选）" clearable style="width: 100%">
                  <el-option v-for="s in studentOptions" :key="s.id"
                             :label="s.real_name + ' (' + s.student_no + ')'" :value="s.id" />
                </el-select>
              </el-form-item>
              <el-button type="primary" @click="runAiAnalysis" :loading="aiLoading">AI分析</el-button>
            </div>
            <div v-if="aiResult" class="ai-result-card">
              <div class="ai-result-header">分析结果</div>
              <div class="ai-result-body">
                <div class="ai-result-item">
                  <span class="result-label">情绪评分</span>
                  <span class="result-value" :style="{ color: getScoreColor(aiResult.score) }">{{ aiResult.score }}</span>
                </div>
                <div class="ai-result-item">
                  <span class="result-label">情绪标签</span>
                  <span class="result-value">{{ aiResult.tag }}</span>
                </div>
                <div class="ai-result-item" style="grid-column: 1 / -1">
                  <span class="result-label">分析说明</span>
                  <span class="result-value" style="font-size: 13px; font-weight: 400">{{ aiResult.reason }}</span>
                </div>
                <div class="ai-result-item">
                  <span class="result-label">当前风险</span>
                  <span :class="['risk-tag', getRiskClass(aiResult.risk_level)]">{{ aiResult.risk_level }}</span>
                </div>
              </div>
            </div>
          </div>
        </el-tab-pane>
      </el-tabs>
    </div>

    <div class="chart-section" style="margin-top: 20px" v-if="chartData.length > 0">
      <div class="section-header">情绪变化趋势</div>
      <div class="chart-container">
        <div ref="chartRef" style="width: 100%; height: 300px"></div>
      </div>
    </div>

    <div v-if="!isEmployee" class="resources-section" style="margin-top: 20px">
      <div class="section-header">心理资源推荐</div>
      <div class="resources-grid">
        <div class="resource-card" v-for="r in resources" :key="r.title">
          <div class="resource-icon">{{ r.icon }}</div>
          <div class="resource-info">
            <span class="resource-title">{{ r.title }}</span>
            <span class="resource-desc">{{ r.desc }}</span>
          </div>
        </div>
      </div>
    </div>

    <div class="table-card" style="margin-top: 20px">
      <div class="table-header">
        <span>{{ isEmployee ? '所有预警' : '预警记录' }}</span>
      </div>
      <el-table :data="alerts" style="width: 100%" empty-text="暂无预警记录">
        <el-table-column prop="student_id" label="学生ID" width="100" v-if="isEmployee" />
        <el-table-column prop="risk_level" label="风险等级" width="100">
          <template #default="{ row }">
            <span :class="['risk-tag', getRiskClass(row.risk_level)]">{{ row.risk_level }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="trigger_reason" label="触发原因" min-width="300" show-overflow-tooltip />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <span :class="['status-tag', row.status === '未处理' ? 'status-warning' : 'status-success']">{{ row.status }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="create_time" label="时间" width="170" />
        <el-table-column label="操作" width="120" fixed="right">
          <template #default="{ row }">
            <el-button v-if="isEmployee && row.status === '未处理'" size="small" type="primary" class="action-btn" @click="handleAlert(row.id)">跟进</el-button>
            <span v-else-if="row.status !== '未处理'" class="handled-text">已处理</span>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <el-dialog v-model="showAppointment" title="预约心理咨询" width="500px" class="theme-dialog">
      <el-form :model="apptForm" label-width="80px">
        <el-form-item label="预约日期" required>
          <el-date-picker v-model="apptForm.date" type="date" value-format="YYYY-MM-DD" placeholder="选择日期" style="width: 100%" />
        </el-form-item>
        <el-form-item label="时段" required>
          <el-select v-model="apptForm.time" style="width: 100%">
            <el-option label="上午 9:00-10:00" value="09:00-10:00" />
            <el-option label="上午 10:00-11:00" value="10:00-11:00" />
            <el-option label="下午 14:00-15:00" value="14:00-15:00" />
            <el-option label="下午 15:00-16:00" value="15:00-16:00" />
            <el-option label="下午 16:00-17:00" value="16:00-17:00" />
          </el-select>
        </el-form-item>
        <el-form-item label="咨询师">
          <el-select v-model="apptForm.counselor" style="width: 100%">
            <el-option label="张老师（擅长：情绪管理）" value="张老师" />
            <el-option label="李老师（擅长：学业压力）" value="李老师" />
            <el-option label="王老师（擅长：人际关系）" value="王老师" />
          </el-select>
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="apptForm.remark" type="textarea" :rows="3" placeholder="简单描述您想咨询的问题..." />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showAppointment = false">取消</el-button>
        <el-button type="primary" @click="handleAppointment">提交预约</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, watch, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import { useUserStore } from '@/store'
import request from '@/api/request'
import * as echarts from 'echarts'

const userStore = useUserStore()
const isEmployee = userStore.userType === 'EMPLOYEE' || userStore.userType === 'ADMIN'

const profile = ref<any>({ emotion_score: 0, risk_level: '正常', total_interaction_count: 0, latest_emotion_tag: '' })
const alerts = ref<any[]>([])
const showAppointment = ref(false)
const apptForm = ref({ date: '', time: '', counselor: '张老师', remark: '' })

const activeFeedbackTab = ref(isEmployee ? 'teacher' : 'self')

const resources = [
  { icon: '🧘', title: '正念冥想', desc: '10分钟呼吸放松练习' },
  { icon: '🎵', title: '放松音乐', desc: '自然白噪音助眠' },
  { icon: '📖', title: '心理科普', desc: '情绪管理小技巧' },
  { icon: '💪', title: '减压运动', desc: '居家拉伸训练指南' },
]

const emojis = [
  { icon: '😊', label: '很好', score: 90, value: 'great' },
  { icon: '😐', label: '一般', score: 60, value: 'ok' },
  { icon: '😢', label: '难过', score: 35, value: 'sad' },
  { icon: '😡', label: '烦躁', score: 25, value: 'angry' },
  { icon: '😰', label: '焦虑', score: 20, value: 'anxious' },
]

function getScoreColor(score: number) {
  if (score >= 80) return '#34d399'
  if (score >= 60) return '#fbbf24'
  return '#f87171'
}

function getRiskClass(level: string) {
  const map: Record<string, string> = {
    '正常': 'risk-normal', '低风险': 'risk-low', '中风险': 'risk-mid', '高风险': 'risk-high',
  }
  return map[level] || 'risk-normal'
}

// ── Teacher Feedback ──
const teacherForm = ref({ student_id: null as number | null, emotion_score: 75, emotion_tag: '', remark: '' })
const teacherLoading = ref(false)
const studentOptions = ref<any[]>([])
const searchLoading = ref(false)

async function searchStudents(keyword: string) {
  if (!keyword) return
  searchLoading.value = true
  try {
    const res = await request.get('/student/list', { params: { keyword, page_size: 20 } })
    studentOptions.value = res.data.list || []
  } catch { studentOptions.value = [] }
  searchLoading.value = false
}

async function submitTeacherFeedback() {
  if (!teacherForm.value.student_id) { ElMessage.warning('请选择学生'); return }
  teacherLoading.value = true
  try {
    await request.post('/student/psych/feedback', teacherForm.value)
    ElMessage.success('情绪评分已提交')
    teacherForm.value = { student_id: null, emotion_score: 75, emotion_tag: '', remark: '' }
    refreshProfileAndChart()
  } catch { ElMessage.error('提交失败') }
  teacherLoading.value = false
}

// ── Self Assessment ──
const selfForm = ref({ emotion_score: 75, emotion_tag: '', remark: '' })
const selfLoading = ref(false)

function selectEmoji(e: typeof emojis[0]) {
  selfForm.value.emotion_score = e.score
  selfForm.value.emotion_tag = e.label
}

async function submitSelfAssessment() {
  selfLoading.value = true
  try {
    await request.post('/student/psych/self-assessment', selfForm.value)
    ElMessage.success('自评已提交')
    selfForm.value = { emotion_score: 75, emotion_tag: '', remark: '' }
    refreshProfileAndChart()
  } catch { ElMessage.error('提交失败') }
  selfLoading.value = false
}

// ── AI Analysis ──
const aiText = ref('')
const aiStudentId = ref<number | null>(null)
const aiLoading = ref(false)
const aiResult = ref<any>(null)

async function runAiAnalysis() {
  if (!aiText.value.trim()) { ElMessage.warning('请输入文本内容'); return }
  aiLoading.value = true
  aiResult.value = null
  try {
    const body: any = { text: aiText.value }
    if (isEmployee && aiStudentId.value) body.student_id = aiStudentId.value
    const res = await request.post('/student/psych/analyze', body)
    aiResult.value = res.data
    ElMessage.success('AI分析完成')
    refreshProfileAndChart()
  } catch { ElMessage.error('分析失败') }
  aiLoading.value = false
}

// ── Chart ──
const chartRef = ref<HTMLDivElement | null>(null)
const chartData = ref<{ time: string; score: number }[]>([])
let chartInstance: echarts.ECharts | null = null

function renderChart() {
  if (!chartRef.value || chartData.value.length === 0) return
  if (!chartInstance) {
    chartInstance = echarts.init(chartRef.value)
  }
  chartInstance.setOption({
    tooltip: { trigger: 'axis' },
    grid: { left: 50, right: 20, top: 20, bottom: 30 },
    xAxis: {
      type: 'category',
      data: chartData.value.map(d => {
        const t = d.time.slice(5, 16)
        return t.replace('T', ' ')
      }),
      axisLabel: { color: '#999', fontSize: 11 },
      axisLine: { lineStyle: { color: '#333' } },
    },
    yAxis: {
      type: 'value', min: 0, max: 100,
      axisLabel: { color: '#999', fontSize: 11 },
      splitLine: { lineStyle: { color: 'rgba(255,255,255,0.06)' } },
    },
    series: [
      {
        type: 'line',
        data: chartData.value.map(d => d.score),
        smooth: true,
        symbol: 'circle',
        symbolSize: 8,
        lineStyle: { width: 2, color: '#4f46e5' },
        itemStyle: {
          color: (params: any) => {
            const v = params.value as number
            if (v >= 80) return '#34d399'
            if (v >= 60) return '#fbbf24'
            return '#f87171'
          },
        },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(79,70,229,0.25)' },
            { offset: 1, color: 'rgba(79,70,229,0.02)' },
          ]),
        },
      },
    ],
  })
}

async function refreshProfileAndChart() {
  if (!isEmployee) {
    const pRes = await request.get('/student/psych/profile')
    profile.value = pRes.data
    const hRes = await request.get('/student/psych/history')
    const history = hRes.data.emotion_history || []
    chartData.value = history.map((h: any) => ({ time: h.time, score: h.score }))
    nextTick(renderChart)
  }
}

// ── Alerts ──
async function handleAlert(alertId: number) {
  await request.put(`/student/psych/alerts/${alertId}/handle`)
  ElMessage.success('已标记跟进')
  fetchData()
}

async function fetchData() {
  if (!isEmployee) {
    const pRes = await request.get('/student/psych/profile')
    profile.value = pRes.data
    const hRes = await request.get('/student/psych/history')
    const history = hRes.data.emotion_history || []
    chartData.value = history.map((h: any) => ({ time: h.time, score: h.score }))
    nextTick(renderChart)
  }
  const aRes = await request.get('/student/psych/alerts')
  alerts.value = aRes.data
}

function handleAppointment() {
  ElMessage.success('预约已提交，咨询师将尽快与您联系')
  showAppointment.value = false
  apptForm.value = { date: '', time: '', counselor: '张老师', remark: '' }
}

onMounted(fetchData)
</script>

<style scoped>
.psych-page { max-width: 1200px; margin: 0 auto; }
.page-title { font-size: 20px; font-weight: 600; color: var(--text-primary); margin: 0 0 20px; }

.profile-card { background: var(--bg-card); border-radius: var(--radius); border: 1px solid var(--border-color); overflow: hidden; }
.profile-header { padding: 14px 20px; font-size: 15px; font-weight: 600; color: var(--text-primary); border-bottom: 1px solid var(--border-color); }
.profile-body { display: grid; grid-template-columns: 1fr 1fr; gap: 0; }
.profile-item { padding: 16px 20px; border-bottom: 1px solid rgba(255,255,255,0.04); }
.profile-item:nth-child(n+3) { border-bottom: none; }
.profile-label { display: block; font-size: 12px; color: var(--text-muted); margin-bottom: 6px; }
.profile-value { font-size: 22px; font-weight: 700; }

.risk-tag { display: inline-block; padding: 3px 12px; border-radius: 4px; font-size: 13px; font-weight: 500; }
.risk-normal { background: rgba(16,185,129,0.1); color: #0D9488; }
.risk-low { background: rgba(59,130,246,0.1); color: #60a5fa; }
.risk-mid { background: rgba(245,158,11,0.1); color: #D97706; }
.risk-high { background: rgba(239,68,68,0.1); color: #DC2626; }

.feedback-section { background: var(--bg-card); border-radius: var(--radius); border: 1px solid var(--border-color); overflow: hidden; }
.section-header { padding: 14px 20px; font-size: 15px; font-weight: 600; color: var(--text-primary); border-bottom: 1px solid var(--border-color); }

.score-slider-wrap { display: flex; align-items: center; gap: 12px; width: 100%; }
.score-badge { display: inline-flex; align-items: center; justify-content: center; min-width: 36px; height: 28px; border-radius: 6px; color: #fff; font-size: 13px; font-weight: 700; padding: 0 8px; flex-shrink: 0; }

.emoji-picker { display: flex; gap: 12px; flex-wrap: wrap; }
.emoji-item { display: flex; flex-direction: column; align-items: center; gap: 4px; padding: 12px 16px; border-radius: 10px; cursor: pointer; border: 2px solid transparent; transition: all .2s; background: rgba(255,255,255,0.03); }
.emoji-item:hover { border-color: rgba(30,64,175,0.3); background: rgba(30,64,175,0.05); }
.emoji-item.active { border-color: var(--primary-light); background: rgba(30,64,175,0.1); }
.emoji-icon { font-size: 32px; line-height: 1; }
.emoji-label { font-size: 12px; color: var(--text-muted); }

.ai-result-card { margin-top: 16px; background: rgba(30,64,175,0.04); border: 1px solid rgba(30,64,175,0.12); border-radius: 10px; overflow: hidden; }
.ai-result-header { padding: 10px 16px; font-size: 13px; font-weight: 600; color: var(--primary-light); border-bottom: 1px solid rgba(30,64,175,0.1); }
.ai-result-body { display: grid; grid-template-columns: 1fr 1fr; gap: 0; }
.ai-result-item { padding: 12px 16px; display: flex; flex-direction: column; gap: 4px; border-bottom: 1px solid rgba(255,255,255,0.04); }
.result-label { font-size: 11px; color: var(--text-muted); text-transform: uppercase; letter-spacing: .5px; }
.result-value { font-size: 18px; font-weight: 700; }

.chart-section { background: var(--bg-card); border-radius: var(--radius); border: 1px solid var(--border-color); overflow: hidden; }
.chart-container { padding: 16px 20px; }

.table-header { padding: 14px 20px; font-size: 15px; font-weight: 600; color: var(--text-primary); border-bottom: 1px solid var(--border-color); }

.status-tag { display: inline-block; padding: 2px 10px; border-radius: 4px; font-size: 12px; font-weight: 500; }
.status-success { background: rgba(16,185,129,0.1); color: #0D9488; }
.status-warning { background: rgba(245,158,11,0.1); color: #D97706; }


.handled-text { font-size: 12px; color: var(--text-muted); }

.resources-section { background: var(--bg-card); border-radius: var(--radius); border: 1px solid var(--border-color); overflow: hidden; }
.section-header { padding: 14px 20px; font-size: 15px; font-weight: 600; color: var(--text-primary); border-bottom: 1px solid var(--border-color); }
.resources-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 0; }
.resource-card { display: flex; align-items: center; gap: 12px; padding: 16px 20px; border-bottom: 1px solid rgba(255,255,255,0.04); transition: var(--transition); cursor: pointer; }
.resource-card:hover { background: rgba(30,64,175,0.04); }
.resource-card:nth-last-child(-n+2) { border-bottom: none; }
.resource-icon { font-size: 28px; flex-shrink: 0; }
.resource-info { flex: 1; }
.resource-title { display: block; font-size: 14px; font-weight: 500; color: var(--text-primary); }
.resource-desc { display: block; font-size: 12px; color: var(--text-muted); margin-top: 2px; }

.page-toolbar { display: flex; align-items: center; justify-content: space-between; margin-bottom: 20px; }
.page-title { font-size: 20px; font-weight: 600; color: var(--text-primary); margin: 0; }
</style>
