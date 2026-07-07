<template>
  <div class="student-page">
    <div class="sub-nav">
      <router-link v-if="isEmployee" to="/admin/student/list" class="sub-nav-item" active-class="sub-nav-active">学生列表</router-link>
      <router-link to="/admin/student/dashboard" class="sub-nav-item" active-class="sub-nav-active" v-if="!isEmployee">学生首页</router-link>
      <router-link to="/admin/student/academic" class="sub-nav-item" active-class="sub-nav-active" v-if="!isEmployee">学业中心</router-link>
      <router-link to="/admin/student/leaves" class="sub-nav-item" active-class="sub-nav-active">请假审批</router-link>
      <router-link to="/admin/student/psych" class="sub-nav-item" active-class="sub-nav-active">心理关怀</router-link>
      <router-link to="/admin/student/feedback" class="sub-nav-item" active-class="sub-nav-active">投诉反馈</router-link>
      <router-link to="/admin/student/progress" class="sub-nav-item" active-class="sub-nav-active" v-if="!isEmployee">进度追踪</router-link>
    </div>

    <div class="page-toolbar">
      <h2 class="page-title">学生列表</h2>
      <el-input v-model="keyword" placeholder="搜索学生姓名/学号" clearable style="width: 200px">
        <template #prefix><el-icon><Search /></el-icon></template>
      </el-input>
    </div>

    <div class="table-card">
      <el-table :data="students" style="width: 100%" empty-text="暂无学生数据">
        <el-table-column prop="student_no" label="学号" width="120" />
        <el-table-column prop="real_name" label="姓名" width="120" />
        <el-table-column prop="gender" label="性别" width="80" />
        <el-table-column prop="education" label="学历" width="100" />
        <el-table-column prop="target_country" label="目标国家" width="120" />
        <el-table-column prop="project_type" label="项目类型" width="120" />
        <el-table-column prop="class_teacher_name" label="班主任" width="100" v-if="isEmployee" />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <span :class="['status-tag', getStatusClass(row.status)]">{{ row.status }}</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button size="small" class="action-btn" @click="showDetail(row)">详情</el-button>
            <el-button size="small" class="action-btn" @click="showScores(row)">成绩</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-wrapper" v-if="total > 0">
        <el-pagination v-model:current-page="page" :page-size="pageSize" :total="total" layout="total, prev, pager, next" background small />
      </div>
    </div>

    <el-dialog v-model="detailVisible" title="学生详情" width="600px">
      <el-descriptions :column="2" border v-if="detailData">
        <el-descriptions-item label="学号">{{ detailData.student_no }}</el-descriptions-item>
        <el-descriptions-item label="姓名">{{ detailData.real_name }}</el-descriptions-item>
        <el-descriptions-item label="性别">{{ detailData.gender }}</el-descriptions-item>
        <el-descriptions-item label="学历">{{ detailData.education }}</el-descriptions-item>
        <el-descriptions-item label="目标国家">{{ detailData.target_country }}</el-descriptions-item>
        <el-descriptions-item label="项目类型">{{ detailData.project_type }}</el-descriptions-item>
        <el-descriptions-item label="班主任">{{ detailData.class_teacher_name || '-' }}</el-descriptions-item>
        <el-descriptions-item label="状态">{{ detailData.status }}</el-descriptions-item>
        <el-descriptions-item label="手机号">{{ detailData.phone || '-' }}</el-descriptions-item>
        <el-descriptions-item label="入学日期">{{ detailData.enrollment_date || '-' }}</el-descriptions-item>
      </el-descriptions>
    </el-dialog>

    <el-dialog v-model="scoreVisible" title="学生成绩" width="700px">
      <el-table :data="scores" style="width: 100%" empty-text="暂无成绩数据">
        <el-table-column prop="subject" label="科目" width="120" />
        <el-table-column prop="score" label="成绩" width="100" />
        <el-table-column prop="exam_type" label="考试类型" width="120" />
        <el-table-column prop="exam_date" label="考试日期" width="120" />
        <el-table-column prop="remark" label="备注" />
      </el-table>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { Search } from '@element-plus/icons-vue'
import { useUserStore } from '@/store'
import request from '@/api/request'

const userStore = useUserStore()
const isEmployee = userStore.userType === 'EMPLOYEE' || userStore.userType === 'ADMIN'

const students = ref<any[]>([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(20)
const keyword = ref('')

const detailVisible = ref(false)
const detailData = ref<any>(null)
const scoreVisible = ref(false)
const scores = ref<any[]>([])

function showDetail(row: any) {
  detailData.value = row
  detailVisible.value = true
}

async function showScores(row: any) {
  scores.value = []
  scoreVisible.value = true
  try {
    const res = await request.get('/student/scores', { params: { student_id: row.id } })
    scores.value = res.data || []
  } catch { /* ignore */ }
}

function getStatusClass(status: string) {
  const map: Record<string, string> = {
    '在读': 'status-success',
    '休学': 'status-warning',
    '毕业': 'status-info',
    '退学': 'status-danger',
  }
  return map[status] || 'status-info'
}

async function fetchData() {
  const params: any = { page: page.value, page_size: pageSize.value }
  if (keyword.value) params.keyword = keyword.value
  const res = await request.get('/student/list', { params })
  students.value = res.data.list
  total.value = res.data.total
}

onMounted(fetchData)
</script>

<style scoped>
.student-page {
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

.page-toolbar :deep(.el-input__wrapper) {
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid var(--border-color);
  box-shadow: none;
  border-radius: 8px;
}
.page-toolbar :deep(.el-input__inner) { color: var(--text-primary); }
.page-toolbar :deep(.el-input__prefix) { color: var(--text-muted); }



.status-tag {
  display: inline-block;
  padding: 2px 10px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 500;
}
.status-success { background: rgba(16, 185, 129, 0.1); color: #0D9488; }
.status-warning { background: rgba(245, 158, 11, 0.1); color: #D97706; }
.status-info { background: rgba(59, 130, 246, 0.1); color: #60a5fa; }
.status-danger { background: rgba(239, 68, 68, 0.1); color: #DC2626; }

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



.sub-nav {
  display: flex;
  gap: 4px;
  margin-bottom: 20px;
  background: var(--bg-card);
  border-radius: var(--radius);
  border: 1px solid var(--border-color);
  padding: 4px;
}

.sub-nav-item {
  padding: 8px 20px;
  font-size: 14px;
  color: var(--text-secondary);
  border-radius: 6px;
  cursor: pointer;
  transition: var(--transition);
  text-decoration: none;
}

.sub-nav-item:hover {
  color: var(--text-primary);
  background: rgba(255, 255, 255, 0.05);
}

.sub-nav-active {
  background: var(--gradient-primary) !important;
  color: #fff !important;
  font-weight: 500;
}
</style>
