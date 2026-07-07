<template>
  <div class="sys-page">
    <div class="page-toolbar">
      <h2 class="page-title">研判任务</h2>
      <el-button type="primary" :icon="Plus" @click="showCreate = true">新建任务</el-button>
    </div>

    <div class="table-card">
      <el-table :data="tasks" style="width: 100%" empty-text="暂无任务">
        <el-table-column prop="task_name" label="任务名称" min-width="200" />
        <el-table-column prop="source_type" label="来源类型" width="100">
          <template #default="{ row }">
            <el-tag size="small">{{ row.source_type }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="total_count" label="总数" width="80" />
        <el-table-column prop="success_count" label="成功" width="80" />
        <el-table-column prop="fail_count" label="失败" width="80" />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status === '已完成' ? 'success' : 'warning'" size="small">{{ row.status }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="create_time" label="创建时间" width="180" />
        <el-table-column label="操作" width="120" fixed="right">
          <template #default="{ row }">
            <el-button size="small" class="action-btn" @click="viewTask(row)">查看结果</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <el-dialog v-model="showCreate" title="上传文件研判" width="520px" class="theme-dialog">
      <el-form :model="taskForm" label-width="100px">
        <el-form-item label="任务名称" required>
          <el-input v-model="taskForm.task_name" />
        </el-form-item>
        <el-form-item label="文件类型" required>
          <el-select v-model="taskForm.source_type" style="width: 100%">
            <el-option label="PDF文件" value="pdf" />
            <el-option label="Excel文件" value="excel" />
          </el-select>
        </el-form-item>
        <el-form-item label="上传文件" required>
          <el-upload
            ref="uploadRef"
            :auto-upload="false"
            :limit="1"
            :accept="taskForm.source_type === 'pdf' ? '.pdf,.txt,.docx' : '.xlsx,.xls'"
            :on-change="handleFileChange"
          >
            <el-button type="primary" plain>选择文件</el-button>
            <template #tip>
              <div class="el-upload__tip" style="color: var(--text-muted); font-size: 12px;">
                {{ taskForm.source_type === 'pdf' ? '支持 .pdf .txt .docx 格式的客户简历或文档' : '支持 .xlsx 格式，第一行为表头（含姓名列）' }}
              </div>
            </template>
          </el-upload>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreate = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleCreate">创建并研判</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="showResults" title="研判结果详情" width="900px" class="theme-dialog">
      <template v-if="currentTask">
        <div class="result-summary">
          <span>任务：{{ currentTask.task_name }}</span>
          <el-tag size="small" type="success" class="summary-tag">成功 {{ currentTask.success_count }}</el-tag>
          <el-tag size="small" type="danger" class="summary-tag">失败 {{ currentTask.fail_count }}</el-tag>
        </div>
        <el-table :data="taskResults" style="width: 100%" empty-text="暂无结果" max-height="500">
          <el-table-column prop="customer_name" label="客户" width="120" />
          <el-table-column prop="match_score" label="匹配分" width="80">
            <template #default="{ row }">
              <span :style="{ color: scoreColor(row.match_score), fontWeight: 600 }">{{ row.match_score }}</span>
            </template>
          </el-table-column>
          <el-table-column prop="match_result" label="结果" width="100">
            <template #default="{ row }">
              <el-tag :type="tagType(row.match_result)" size="small">{{ row.match_result }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="judge_reason" label="研判说明" min-width="300">
            <template #default="{ row }">
              <span class="reason-cell">{{ row.judge_reason ? row.judge_reason.slice(0, 120) + (row.judge_reason.length > 120 ? '...' : '') : '-' }}</span>
            </template>
          </el-table-column>
          <el-table-column prop="recommended_projects" label="推荐产品" width="180">
            <template #default="{ row }">
              <div v-if="row.recommended_projects?.length">
                <el-tag v-for="(p, i) in row.recommended_projects.slice(0, 2)" :key="i" size="small" style="margin-right: 4px; margin-bottom: 2px;">
                  {{ p.product_name }} {{ p.score }}分
                </el-tag>
              </div>
              <span v-else class="text-muted">-</span>
            </template>
          </el-table-column>
        </el-table>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { Plus } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { listJudgeTasks, createJudgeTaskWithFile, getJudgeResults } from '@/api/lead-judge'
import type { UploadFile, UploadInstance } from 'element-plus'

const tasks = ref<any[]>([])
const showCreate = ref(false)
const submitting = ref(false)
const uploadRef = ref<UploadInstance>()
const selectedFile = ref<File | null>(null)

const taskForm = ref({
  task_name: '',
  source_type: 'pdf',
})

const showResults = ref(false)
const currentTask = ref<any>(null)
const taskResults = ref<any[]>([])

function handleFileChange(uploadFile: UploadFile) {
  if (uploadFile.raw) {
    selectedFile.value = uploadFile.raw
  }
}

function scoreColor(score: number) {
  if (score >= 80) return '#34d399'
  if (score >= 60) return '#fbbf24'
  if (score >= 40) return '#f97316'
  return '#f87171'
}

function tagType(result: string) {
  if (result === '强烈推荐' || result === '推荐') return 'success'
  if (result === '待确认') return 'warning'
  return 'danger'
}

async function handleCreate() {
  if (!taskForm.value.task_name) {
    ElMessage.warning('请输入任务名称')
    return
  }
  if (!selectedFile.value) {
    ElMessage.warning('请选择文件')
    return
  }
  submitting.value = true
  try {
    const fd = new FormData()
    fd.append('task_name', taskForm.value.task_name)
    fd.append('source_type', taskForm.value.source_type)
    fd.append('file', selectedFile.value)
    await createJudgeTaskWithFile(fd)
    ElMessage.success('任务创建成功，研判已完成')
    showCreate.value = false
    taskForm.value = { task_name: '', source_type: 'pdf' }
    selectedFile.value = null
    uploadRef.value?.clearFiles()
    loadData()
  } catch {
    // handled by interceptor
  } finally {
    submitting.value = false
  }
}

async function viewTask(task: any) {
  currentTask.value = task
  try {
    const res = await getJudgeResults(task.id)
    taskResults.value = res.data || []
  } catch {
    taskResults.value = []
  }
  showResults.value = true
}

async function loadData() {
  const res = await listJudgeTasks()
  tasks.value = res.data
}

onMounted(loadData)
</script>

<style scoped>
.sys-page { max-width: 1200px; margin: 0 auto; }
.page-toolbar { display: flex; align-items: center; justify-content: space-between; margin-bottom: 20px; }
.page-title { font-size: 20px; font-weight: 600; color: var(--text-primary); margin: 0; }
.table-card { background: var(--bg-card); border-radius: var(--radius); border: 1px solid var(--border-color); overflow: hidden; }
.table-card :deep(.el-table) { background: transparent; color: var(--text-primary); }
.table-card :deep(.el-table th.el-table__cell) { background: rgba(0,0,0,0.2); color: var(--text-secondary); font-weight: 600; border-bottom: 1px solid var(--border-color); }
.table-card :deep(.el-table td.el-table__cell) { background: transparent; border-bottom: 1px solid rgba(255,255,255,0.04); }
.table-card :deep(.el-table tr:hover td.el-table__cell) { background: rgba(79,70,229,0.04); }
.table-card :deep(.el-table__inner-wrapper::before) { display: none; }
.action-btn { background: transparent; color: var(--primary-light); border: 1px solid rgba(79,70,229,0.2); border-radius: 6px; }
.action-btn:hover { background: rgba(79,70,229,0.1); color: var(--primary-light); }
.theme-dialog :deep(.el-dialog) { background: var(--bg-card); border: 1px solid var(--border-color); border-radius: var(--radius); }
.theme-dialog :deep(.el-dialog__title) { color: var(--text-primary); }
.theme-dialog :deep(.el-dialog__body) { color: var(--text-secondary); }
.theme-dialog :deep(.el-input__wrapper) { background: rgba(255,255,255,0.05); border: 1px solid var(--border-color); box-shadow: none; border-radius: 8px; }
.theme-dialog :deep(.el-input__inner) { color: var(--text-primary); }

.result-summary { margin-bottom: 16px; font-size: 14px; color: var(--text-primary); display: flex; align-items: center; gap: 8px; }
.summary-tag { margin-left: 0; }
.reason-cell { font-size: 13px; color: var(--text-secondary); line-height: 1.4; }
.text-muted { color: var(--text-muted); }
</style>
