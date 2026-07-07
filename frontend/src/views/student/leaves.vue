<template>
  <div class="student-page">
    <div class="page-toolbar">
      <h2 class="page-title">请假审批</h2>
      <div class="toolbar-right">
        <el-button v-if="!isEmployee" type="primary" :icon="Plus" @click="showCreate = true">提交请假</el-button>
      </div>
    </div>

    <div class="table-card">
      <el-table :data="leaves" style="width: 100%" empty-text="暂无请假记录">
        <el-table-column prop="student_name" label="学生" width="120" v-if="isEmployee" />
        <el-table-column prop="title" label="标题" min-width="180" show-overflow-tooltip />
        <el-table-column label="时间" width="280">
          <template #default="{ row }">
            {{ row.start_time }} ~ {{ row.end_time }}
          </template>
        </el-table-column>
        <el-table-column prop="reason" label="事由" min-width="200" show-overflow-tooltip />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <span :class="['status-tag', getStatusClass(row.status)]">{{ row.status }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="create_time" label="提交时间" width="170" />
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button v-if="isEmployee && row.status === '待审批'" size="small" type="success" class="action-btn" @click="handleApprove(row, 'approved')">通过</el-button>
            <el-button v-if="isEmployee && row.status === '待审批'" size="small" type="danger" class="action-btn" @click="handleApprove(row, 'rejected')">驳回</el-button>
            <span v-if="row.approve_comment" class="approve-comment">{{ row.approve_comment }}</span>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <el-dialog v-model="showCreate" title="提交请假申请" width="550px" class="theme-dialog">
      <el-form :model="createForm" label-width="80px">
        <el-form-item label="标题" required>
          <el-input v-model="createForm.title" placeholder="请假标题" />
        </el-form-item>
        <el-form-item label="开始时间" required>
          <el-date-picker v-model="createForm.start_time" type="datetime" value-format="YYYY-MM-DD HH:mm:ss" placeholder="选择开始时间" style="width: 100%" />
        </el-form-item>
        <el-form-item label="结束时间" required>
          <el-date-picker v-model="createForm.end_time" type="datetime" value-format="YYYY-MM-DD HH:mm:ss" placeholder="选择结束时间" style="width: 100%" />
        </el-form-item>
        <el-form-item label="事由" required>
          <el-input v-model="createForm.reason" type="textarea" :rows="4" placeholder="请填写请假事由..." />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreate = false">取消</el-button>
        <el-button type="primary" @click="handleCreate">提交</el-button>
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
const leaves = ref<any[]>([])
const showCreate = ref(false)
const createForm = ref({ title: '', start_time: '', end_time: '', reason: '' })

function getStatusClass(status: string) {
  const map: Record<string, string> = { '待审批': 'status-warning', '已通过': 'status-success', '已驳回': 'status-danger' }
  return map[status] || 'status-info'
}

async function fetchData() {
  const params: any = {}
  if (isEmployee) params.all = true
  const res = await request.get('/student/admin-services', { params })
  leaves.value = res.data
}

async function handleCreate() {
  await request.post('/student/admin-services/leave', createForm.value)
  ElMessage.success('请假申请已提交')
  showCreate.value = false
  createForm.value = { title: '', start_time: '', end_time: '', reason: '' }
  fetchData()
}

async function handleApprove(row: any, status: string) {
  try {
    await ElMessageBox.prompt(`请输入${status === 'approved' ? '通过' : '驳回'}意见`, '审批确认')
    const res = await request.put(`/student/admin-services/${row.id}/approve`, { status, comment: '' })
    ElMessage.success('审批完成')
    fetchData()
  } catch {}
}

onMounted(fetchData)
</script>

<style scoped>
.student-page { max-width: 1200px; margin: 0 auto; }
.page-toolbar { display: flex; align-items: center; justify-content: space-between; margin-bottom: 20px; }
.page-title { font-size: 20px; font-weight: 600; color: var(--text-primary); margin: 0; }

.status-tag { display: inline-block; padding: 2px 10px; border-radius: 4px; font-size: 12px; font-weight: 500; }
.status-success { background: rgba(16,185,129,0.1); color: #0D9488; }
.status-warning { background: rgba(245,158,11,0.1); color: #D97706; }
.status-info { background: rgba(59,130,246,0.1); color: #60a5fa; }
.status-danger { background: rgba(239,68,68,0.1); color: #DC2626; }

.approve-comment { font-size: 12px; color: var(--text-muted); }
.theme-dialog :deep(.el-dialog) { background: var(--bg-card); border: 1px solid var(--border-color); border-radius: var(--radius); }
.theme-dialog :deep(.el-dialog__title) { color: var(--text-primary); }
.theme-dialog :deep(.el-dialog__body) { color: var(--text-secondary); }
.theme-dialog :deep(.el-input__wrapper), .theme-dialog :deep(.el-textarea__inner) { background: rgba(255,255,255,0.05); border: 1px solid var(--border-color); box-shadow: none; border-radius: 8px; color: var(--text-primary); }
</style>
