<template>
  <div class="report-page">
    <el-row :gutter="20">
      <el-col :xs="12" :sm="12" :md="6" v-for="card in reportCards" :key="card.type">
        <div class="report-card" @click="generateReport(card.type)">
          <div class="card-icon" :style="{ background: card.bg }">
            <el-icon :size="28"><component :is="card.icon" /></el-icon>
          </div>
          <div class="card-title">{{ card.title }}</div>
          <div class="card-desc">{{ card.desc }}</div>
        </div>
      </el-col>
    </el-row>

    <div class="table-card" style="margin-top: 24px">
      <div class="card-header">
        <span class="card-title-text">报告列表</span>
      </div>
      <el-table :data="reports" style="width: 100%" empty-text="暂无报告">
        <el-table-column prop="report_name" label="报告名称" min-width="200" />
        <el-table-column prop="report_type" label="类型" width="120" />
        <el-table-column prop="report_date" label="报告日期" width="120" />
        <el-table-column prop="create_time" label="生成时间" width="180" />
        <el-table-column label="操作" width="140" fixed="right">
          <template #default="{ row }">
            <el-button size="small" class="action-btn" @click="viewReport(row.id)">查看</el-button>
            <el-button size="small" class="action-btn" @click="exportReport(row.id)">导出</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <el-dialog v-model="showDetail" title="报告详情" width="800px" top="5vh" class="theme-dialog">
      <template v-if="detail">
        <div class="detail-insight" v-if="detail.ai_insight">
          <div class="insight-label">AI 洞察</div>
          <div class="insight-text">{{ detail.ai_insight }}</div>
        </div>
        <div ref="chartRef" style="width: 100%; height: 350px; margin-top: 16px"></div>
        <div class="detail-raw" v-if="rawData">
          <div class="raw-label">数据明细</div>
          <pre class="raw-json">{{ rawData }}</pre>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, nextTick, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { DataAnalysis, Document, Warning, ChatDotSquare } from '@element-plus/icons-vue'
import request from '@/api/request'
import * as echarts from 'echarts'

const reports = ref<any[]>([])
const showDetail = ref(false)
const detail = ref<any>(null)
const chartRef = ref<HTMLDivElement | null>(null)
let chartInstance: echarts.ECharts | null = null

const rawData = ref('')

const reportCards = ref([
  { title: '客户经营分析', type: 'customer', icon: DataAnalysis, bg: 'var(--gradient-info)', desc: '客户数据多维分析' },
  { title: '日报汇总', type: 'daily', icon: Document, bg: 'var(--gradient-success)', desc: '日/周工作汇总' },
  { title: '心理健康周报', type: 'psych', icon: Warning, bg: 'var(--gradient-warning)', desc: '学生心理态势分析' },
  { title: '投诉处理周报', type: 'feedback', icon: ChatDotSquare, bg: 'var(--gradient-danger)', desc: '投诉数据统计' },
])

async function generateReport(type: string) {
  await request.post('/reports/generate', { report_type: type, report_date: new Date().toISOString().slice(0, 10) })
  ElMessage.success('报告已生成')
  fetchData()
}

async function viewReport(id: number) {
  const res = await request.get(`/reports/${id}`)
  detail.value = res.data
  rawData.value = JSON.stringify(res.data.report_data || {}, null, 2)
  showDetail.value = true
  nextTick(renderChart)
}

async function exportReport(id: number) {
  const res = await request.get(`/reports/${id}/export`)
  if (res.data.file_url) {
    window.open(res.data.file_url, '_blank')
  } else if (res.data.content) {
    const blob = new Blob([res.data.content], { type: 'text/html;charset=utf-8' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `report_${id}.html`
    a.click()
    URL.revokeObjectURL(url)
    ElMessage.success('导出成功')
  }
}

function renderChart() {
  if (!chartRef.value || !detail.value) return
  if (!chartInstance) chartInstance = echarts.init(chartRef.value)
  const data = detail.value.report_data || {}
  const type = detail.value.report_type

  if (type === 'customer') {
    const dist = data.status_distribution || {}
    chartInstance.setOption({
      title: { text: '客户状态分布', left: 'center', textStyle: { color: '#ccc', fontSize: 14 } },
      tooltip: { trigger: 'item' },
      series: [{
        type: 'pie', radius: ['30%', '55%'], center: ['50%', '55%'],
        data: Object.entries(dist).map(([k, v]) => ({ name: k, value: v })),
        label: { color: '#ccc' }, itemStyle: { borderRadius: 4 },
      }],
    })
  } else if (type === 'psych') {
    const risk = data.risk_distribution || {}
    chartInstance.setOption({
      title: { text: '风险等级分布', left: 'center', textStyle: { color: '#ccc', fontSize: 14 } },
      tooltip: { trigger: 'item' },
      series: [{
        type: 'pie', radius: ['30%', '55%'],
        data: Object.entries(risk).map(([k, v]) => ({ name: k, value: v })),
        label: { color: '#ccc' }, itemStyle: { borderRadius: 4 },
      }],
    })
  } else if (type === 'feedback') {
    const cat = data.by_category || {}
    chartInstance.setOption({
      title: { text: '反馈分类统计', left: 'center', textStyle: { color: '#ccc', fontSize: 14 } },
      tooltip: { trigger: 'axis' },
      xAxis: { type: 'category', data: Object.keys(cat), axisLabel: { color: '#999' } },
      yAxis: { type: 'value', axisLabel: { color: '#999' }, splitLine: { lineStyle: { color: 'rgba(255,255,255,0.06)' } } },
      series: [{
        type: 'bar', data: Object.values(cat), itemStyle: { borderRadius: [4, 4, 0, 0], color: '#4f46e5' },
      }],
    })
  } else if (type === 'daily') {
    const dept = data.department_summaries || {}
    chartInstance.setOption({
      title: { text: '部门日报统计', left: 'center', textStyle: { color: '#ccc', fontSize: 14 } },
      tooltip: { trigger: 'axis' },
      xAxis: { type: 'category', data: Object.keys(dept), axisLabel: { color: '#999', rotate: 20 } },
      yAxis: { type: 'value', axisLabel: { color: '#999' }, splitLine: { lineStyle: { color: 'rgba(255,255,255,0.06)' } } },
      series: [{
        type: 'bar', data: Object.values(dept), itemStyle: { borderRadius: [4, 4, 0, 0], color: '#34d399' },
      }],
    })
  }
}

async function fetchData() {
  const res = await request.get('/reports', { params: { page: 1, page_size: 20 } })
  reports.value = res.data.list
}

onMounted(fetchData)
</script>

<style scoped>
.report-page { max-width: 1200px; margin: 0 auto; }

.report-card {
  background: var(--bg-card);
  border-radius: var(--radius);
  border: 1px solid var(--border-color);
  padding: 28px 20px;
  text-align: center;
  cursor: pointer;
  transition: var(--transition);
}
.report-card:hover {
  transform: translateY(-6px);
  border-color: transparent;
  box-shadow: 0 8px 32px rgba(79, 70, 229, 0.2);
}
.card-icon {
  display: inline-flex; width: 56px; height: 56px; border-radius: 14px;
  align-items: center; justify-content: center; color: #fff; margin-bottom: 16px;
}
.card-title { font-size: 16px; font-weight: 600; color: var(--text-primary); margin-bottom: 6px; }
.card-desc { font-size: 13px; color: var(--text-muted); }

.table-card { background: var(--bg-card); border-radius: var(--radius); border: 1px solid var(--border-color); overflow: hidden; }
.card-header { padding: 16px 20px; border-bottom: 1px solid var(--border-color); }
.card-title-text { font-size: 16px; font-weight: 600; color: var(--text-primary); }
.table-card :deep(.el-table) { background: transparent; color: var(--text-primary); }
.table-card :deep(.el-table th.el-table__cell) { background: rgba(0,0,0,0.2); color: var(--text-secondary); font-weight: 600; border-bottom: 1px solid var(--border-color); }
.table-card :deep(.el-table td.el-table__cell) { background: transparent; border-bottom: 1px solid rgba(255,255,255,0.04); }
.table-card :deep(.el-table tr:hover td.el-table__cell) { background: rgba(79,70,229,0.04); }
.table-card :deep(.el-table__inner-wrapper::before) { display: none; }

.action-btn { background: transparent; color: var(--primary-light); border: 1px solid rgba(79,70,229,0.2); border-radius: 6px; }
.action-btn:hover { background: rgba(79,70,229,0.1); }

.detail-insight { background: rgba(79,70,229,0.04); border: 1px solid rgba(79,70,229,0.12); border-radius: 10px; padding: 16px; }
.insight-label { font-size: 12px; color: var(--text-muted); margin-bottom: 8px; text-transform: uppercase; letter-spacing: .5px; }
.insight-text { font-size: 14px; color: var(--text-primary); line-height: 1.7; }
.detail-raw { margin-top: 16px; }
.raw-label { font-size: 12px; color: var(--text-muted); margin-bottom: 8px; }
.raw-json { background: rgba(0,0,0,0.2); border-radius: 8px; padding: 12px 16px; font-size: 12px; color: var(--text-secondary); max-height: 200px; overflow: auto; white-space: pre-wrap; }
</style>
