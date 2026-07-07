<template>
  <div class="student-page">
    <div class="page-toolbar">
      <h2 class="page-title">投诉反馈</h2>
      <div class="toolbar-right">
        <el-button v-if="!isEmployee" type="primary" :icon="Plus" @click="showCreate = true">提交反馈</el-button>
      </div>
    </div>

    <div class="table-card">
      <el-table :data="tickets" style="width: 100%" empty-text="暂无反馈记录">
        <el-table-column prop="title" label="标题" min-width="180" show-overflow-tooltip />
        <el-table-column prop="category" label="分类" width="100" />
        <el-table-column prop="priority" label="优先级" width="80">
          <template #default="{ row }">
            <span :class="['priority-tag', getPriorityClass(row.priority)]">{{ row.priority }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <span :class="['status-tag', getStatusClass(row.status)]">{{ row.status }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="ai_summary" label="AI摘要" min-width="200" show-overflow-tooltip />
        <el-table-column prop="create_time" label="提交时间" width="170" />
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button size="small" class="action-btn" @click="showDetail(row)">详情</el-button>
            <el-button v-if="isEmployee && row.status === '待处理'" size="small" type="primary" class="action-btn" @click="showHandle(row)">处理</el-button>
            <el-button v-if="!isEmployee && row.status === '已解决' && !row.satisfaction" size="small" class="action-btn" @click="showRate(row)">评价</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <el-dialog v-model="showCreate" title="提交反馈" width="550px" class="theme-dialog">
      <el-form :model="createForm" label-width="80px">
        <el-form-item label="分类" required>
          <el-select v-model="createForm.category" style="width: 100%">
            <el-option label="教学质量" value="教学质量" />
            <el-option label="服务质量" value="服务质量" />
            <el-option label="系统问题" value="系统问题" />
            <el-option label="其他" value="其他" />
          </el-select>
        </el-form-item>
        <el-form-item label="优先级">
          <el-select v-model="createForm.priority" style="width: 100%">
            <el-option label="普通" value="普通" />
            <el-option label="紧急" value="紧急" />
            <el-option label="非常紧急" value="非常紧急" />
          </el-select>
        </el-form-item>
        <el-form-item label="标题" required>
          <el-input v-model="createForm.title" placeholder="反馈标题" />
        </el-form-item>
        <el-form-item label="内容" required>
          <el-input v-model="createForm.content" type="textarea" :rows="4" placeholder="请详细描述您的问题..." />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreate = false">取消</el-button>
        <el-button type="primary" @click="handleCreate">提交</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="showDetailVisible" title="反馈详情" width="600px" class="theme-dialog">
      <div class="detail-section">
        <div class="detail-row"><span class="detail-label">标题</span><span>{{ detailData.title }}</span></div>
        <div class="detail-row"><span class="detail-label">分类</span><span>{{ detailData.category }}</span></div>
        <div class="detail-row"><span class="detail-label">状态</span><span :class="['status-tag', getStatusClass(detailData.status)]">{{ detailData.status }}</span></div>
        <div class="detail-row"><span class="detail-label">内容</span><span class="detail-content">{{ detailData.content }}</span></div>
        <div class="detail-row" v-if="detailData.solution"><span class="detail-label">解决方案</span><span class="detail-content">{{ detailData.solution }}</span></div>
      </div>
    </el-dialog>

    <el-dialog v-model="showHandleVisible" title="处理反馈" width="500px" class="theme-dialog">
      <el-form :model="handleForm" label-width="80px">
        <el-form-item label="处理结果">
          <el-select v-model="handleForm.status" style="width: 100%">
            <el-option label="已解决" value="已解决" />
            <el-option label="处理中" value="处理中" />
            <el-option label="无效反馈" value="无效反馈" />
          </el-select>
        </el-form-item>
        <el-form-item label="解决方案" required>
          <el-input v-model="handleForm.solution" type="textarea" :rows="4" placeholder="请输入解决方案..." />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showHandleVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit">提交处理</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="showRateVisible" title="评价服务" width="450px" class="theme-dialog">
      <div class="rate-body">
        <p class="rate-hint">请为该反馈的处理结果评分：</p>
        <div class="star-rating">
          <span v-for="n in 5" :key="n" class="star" :class="{ active: n <= rateForm.score }" @click="rateForm.score = n">
            ★
          </span>
        </div>
        <div class="rate-label">{{ rateLabels[rateForm.score - 1] || '' }}</div>
        <el-input v-model="rateForm.comment" type="textarea" :rows="3" placeholder="补充评价（选填）" style="margin-top: 16px" />
      </div>
      <template #footer>
        <el-button @click="showRateVisible = false">取消</el-button>
        <el-button type="primary" @click="submitRate">提交评价</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import { useUserStore } from '@/store'
import request from '@/api/request'

const userStore = useUserStore()
const isEmployee = userStore.userType === 'EMPLOYEE' || userStore.userType === 'ADMIN'
const tickets = ref<any[]>([])
const showCreate = ref(false)
const createForm = ref({ category: '教学质量', title: '', content: '', priority: '普通' })
const showDetailVisible = ref(false)
const detailData = ref<any>({})
const showHandleVisible = ref(false)
const handleForm = ref({ status: '已解决', solution: '' })
const currentTicket = ref<any>(null)
const showRateVisible = ref(false)
const rateForm = ref({ score: 5, comment: '' })
const rateLabels = ['非常差', '较差', '一般', '满意', '非常满意']

function getPriorityClass(priority: string) {
  const map: Record<string, string> = { '普通': 'priority-normal', '紧急': 'priority-urgent', '非常紧急': 'priority-critical' }
  return map[priority] || 'priority-normal'
}

function getStatusClass(status: string) {
  const map: Record<string, string> = { '待处理': 'status-warning', '处理中': 'status-info', '已解决': 'status-success', '无效反馈': 'status-danger' }
  return map[status] || 'status-info'
}

async function fetchData() {
  const params: any = {}
  if (isEmployee) params.all = true
  const res = await request.get('/student/feedback', { params })
  tickets.value = res.data
}

async function handleCreate() {
  await request.post('/student/feedback', createForm.value)
  ElMessage.success('反馈已提交')
  showCreate.value = false
  createForm.value = { category: '教学质量', title: '', content: '', priority: '普通' }
  fetchData()
}

async function showDetail(row: any) {
  const res = await request.get(`/student/feedback/${row.id}`)
  detailData.value = res.data
  showDetailVisible.value = true
}

function showHandle(row: any) {
  currentTicket.value = row
  handleForm.value = { status: '已解决', solution: '' }
  showHandleVisible.value = true
}

async function handleSubmit() {
  await request.put(`/student/feedback/${currentTicket.value.id}/handle`, handleForm.value)
  ElMessage.success('处理成功')
  showHandleVisible.value = false
  fetchData()
}

function showRate(row: any) {
  currentTicket.value = row
  rateForm.value = { score: 5, comment: '' }
  showRateVisible.value = true
}

async function submitRate() {
  await request.post(`/student/feedback/${currentTicket.value.id}/rate`, { satisfaction: rateForm.value.score })
  ElMessage.success('评价成功，感谢您的反馈')
  showRateVisible.value = false
  fetchData()
}

onMounted(fetchData)
</script>

<style scoped>
.student-page { max-width: 1200px; margin: 0 auto; }
.page-toolbar { display: flex; align-items: center; justify-content: space-between; margin-bottom: 20px; }
.page-title { font-size: 20px; font-weight: 600; color: var(--text-primary); margin: 0; }


.priority-tag, .status-tag { display: inline-block; padding: 2px 10px; border-radius: 4px; font-size: 12px; font-weight: 500; }
.priority-normal, .status-info { background: rgba(59,130,246,0.1); color: #60a5fa; }
.priority-urgent, .status-warning { background: rgba(245,158,11,0.1); color: #D97706; }
.priority-critical, .status-danger { background: rgba(239,68,68,0.1); color: #DC2626; }
.status-success { background: rgba(16,185,129,0.1); color: #0D9488; }



.theme-dialog :deep(.el-dialog) { background: var(--bg-card); border: 1px solid var(--border-color); border-radius: var(--radius); }
.theme-dialog :deep(.el-dialog__title) { color: var(--text-primary); }
.theme-dialog :deep(.el-dialog__body) { color: var(--text-secondary); }
.theme-dialog :deep(.el-input__wrapper), .theme-dialog :deep(.el-textarea__inner), .theme-dialog :deep(.el-select__wrapper) { background: rgba(255,255,255,0.05); border: 1px solid var(--border-color); box-shadow: none; border-radius: 8px; color: var(--text-primary); }

.detail-section { padding: 10px 0; }
.detail-row { display: flex; gap: 16px; padding: 10px 0; border-bottom: 1px solid rgba(255,255,255,0.04); }
.detail-row:last-child { border-bottom: none; }
.detail-label { width: 100px; flex-shrink: 0; font-size: 13px; color: var(--text-muted); }
.detail-content { font-size: 14px; color: var(--text-primary); white-space: pre-wrap; line-height: 1.6; }

.rate-body { text-align: center; padding: 10px 0; }
.rate-hint { font-size: 15px; color: var(--text-primary); margin-bottom: 16px; }
.star-rating { display: flex; justify-content: center; gap: 8px; }
.star { font-size: 36px; color: var(--border-color); cursor: pointer; transition: var(--transition); }
.star.active { color: #D97706; text-shadow: 0 0 8px rgba(217,119,6,0.4); }
.star:hover { transform: scale(1.2); }
.rate-label { font-size: 14px; color: var(--text-secondary); margin-top: 8px; }
</style>
