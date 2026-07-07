<template>
  <div class="employee-page">
    <div class="page-toolbar">
      <h2 class="page-title">日报管理</h2>
      <div class="toolbar-right">
        <el-button type="primary" :icon="Plus" @click="showCreate = true">提交日报</el-button>
      </div>
    </div>

    <div class="table-card">
      <el-table :data="reports" style="width: 100%" empty-text="暂无日报">
        <el-table-column prop="report_date" label="日期" width="120" />
        <el-table-column prop="content" label="日报内容" min-width="300" show-overflow-tooltip />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <span :class="['status-tag', row.status === '已提交' ? 'status-success' : 'status-info']">{{ row.status }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="create_time" label="提交时间" width="180" />
        <el-table-column label="操作" width="120" fixed="right">
          <template #default="{ row }">
            <el-button size="small" class="action-btn" @click="viewReport(row)">查看</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-wrapper" v-if="total > 0">
        <el-pagination v-model:current-page="page" :page-size="pageSize" :total="total" layout="total, prev, pager, next" background small />
      </div>
    </div>

    <el-dialog v-model="showCreate" title="提交日报" width="600px" class="theme-dialog">
      <el-form :model="createForm" label-width="100px">
        <el-form-item label="日期" required>
          <el-date-picker v-model="createForm.report_date" type="date" value-format="YYYY-MM-DD" style="width: 100%" />
        </el-form-item>
        <el-form-item label="内容" required>
          <el-input v-model="createForm.content" type="textarea" :rows="6" placeholder="请输入日报内容..." />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreate = false">取消</el-button>
        <el-button type="primary" @click="handleCreate">提交</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="showDetail" title="日报详情" width="700px" class="theme-dialog">
      <el-form label-width="100px" v-if="detailData">
        <el-form-item label="日期">
          <el-input :model-value="detailData.report_date" disabled />
        </el-form-item>
        <el-form-item label="状态">
          <el-tag :type="detailData.status === '已提交' ? 'success' : 'info'">{{ detailData.status }}</el-tag>
        </el-form-item>
        <el-form-item label="日报内容">
          <el-input :model-value="detailData.content" type="textarea" :rows="6" disabled />
        </el-form-item>
        <el-form-item label="AI摘要" v-if="detailData.ai_summary">
          <el-input :model-value="detailData.ai_summary" type="textarea" :rows="3" disabled />
        </el-form-item>
        <el-form-item label="工作分类" v-if="detailData.work_categories">
          <div class="tag-list">
            <el-tag v-for="cat in detailData.work_categories" :key="cat" style="margin-right: 8px">{{ cat }}</el-tag>
          </div>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showDetail = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import request from '@/api/request'

const reports = ref<any[]>([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(20)
const showCreate = ref(false)
const createForm = ref({ report_date: '', content: '' })
const showDetail = ref(false)
const detailData = ref<any>(null)

async function viewReport(row: any) {
  try {
    const res = await request.get(`/employee/daily-reports/${row.id}`)
    detailData.value = res.data
    showDetail.value = true
  } catch {
    ElMessage.error('获取日报详情失败')
  }
}

async function fetchData() {
  const res = await request.get('/employee/daily-reports', { params: { page: page.value, page_size: pageSize.value } })
  reports.value = res.data.list
  total.value = res.data.total
}

async function handleCreate() {
  await request.post('/employee/daily-reports', createForm.value)
  ElMessage.success('提交成功')
  showCreate.value = false
  createForm.value = { report_date: '', content: '' }
  fetchData()
}

onMounted(fetchData)
</script>

<style scoped>
.employee-page {
  max-width: 1200px;
  margin: 0 auto;
}

.page-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 20px;
}

.page-title {
  font-size: 20px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
}

.table-card {
  background: var(--bg-card);
  border-radius: var(--radius);
  border: 1px solid var(--border-color);
  overflow: hidden;
}

.table-card :deep(.el-table) {
  background: transparent;
  color: var(--text-primary);
}

.table-card :deep(.el-table th.el-table__cell) {
  background: rgba(0, 0, 0, 0.2);
  color: var(--text-secondary);
  font-weight: 600;
  border-bottom: 1px solid var(--border-color);
}

.table-card :deep(.el-table td.el-table__cell) {
  background: transparent;
  border-bottom: 1px solid rgba(255, 255, 255, 0.04);
}

.table-card :deep(.el-table tr:hover td.el-table__cell) {
  background: rgba(79, 70, 229, 0.04);
}

.table-card :deep(.el-table__inner-wrapper::before) { display: none; }

.status-tag {
  display: inline-block;
  padding: 2px 10px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 500;
}

.status-success { background: rgba(16, 185, 129, 0.1); color: #34d399; }
.status-info { background: rgba(59, 130, 246, 0.1); color: #60a5fa; }

.pagination-wrapper {
  display: flex;
  justify-content: center;
  padding: 16px;
}

.pagination-wrapper :deep(.el-pagination.is-background .el-pager li) {
  background: rgba(255, 255, 255, 0.05);
  color: var(--text-secondary);
  border-radius: 6px;
}

.pagination-wrapper :deep(.el-pagination.is-background .el-pager li.is-active) {
  background: var(--gradient-primary);
  color: #fff;
}

.pagination-wrapper :deep(.el-pagination button) {
  background: rgba(255, 255, 255, 0.05);
  color: var(--text-secondary);
  border-radius: 6px;
}

.pagination-wrapper :deep(.el-pagination__total) { color: var(--text-muted); }

.action-btn {
  background: transparent;
  color: var(--primary-light);
  border: 1px solid rgba(79, 70, 229, 0.2);
  border-radius: 6px;
}
.action-btn:hover {
  background: rgba(79, 70, 229, 0.1);
  color: var(--primary-light);
}

.theme-dialog :deep(.el-dialog) {
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: var(--radius);
}

.theme-dialog :deep(.el-dialog__title) { color: var(--text-primary); }
.theme-dialog :deep(.el-dialog__body) { color: var(--text-secondary); }
.theme-dialog :deep(.el-input__wrapper),
.theme-dialog :deep(.el-textarea__inner) {
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid var(--border-color);
  box-shadow: none;
  border-radius: 8px;
  color: var(--text-primary);
}
</style>
