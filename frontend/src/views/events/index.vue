<template>
  <div class="events-page">
    <div class="page-toolbar">
      <h2 class="page-title">活动管理</h2>
      <el-button type="primary" :icon="Plus" @click="showCreate = true">创建活动</el-button>
    </div>

    <div class="table-card">
      <el-table :data="events" style="width: 100%" empty-text="暂无活动">
        <el-table-column prop="event_name" label="活动名称" min-width="180" />
        <el-table-column prop="event_type" label="类型" width="80">
          <template #default="{ row }">
            <span class="type-tag">{{ row.event_type === 'online' ? '线上' : '线下' }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="category" label="分类" width="100" />
        <el-table-column label="时间" width="280">
          <template #default="{ row }">
            {{ formatDate(row.start_time) }} ~ {{ formatDate(row.end_time) }}
          </template>
        </el-table-column>
        <el-table-column prop="location" label="地点" width="150" show-overflow-tooltip />
        <el-table-column prop="speaker" label="主讲人" width="100" />
        <el-table-column label="人数" width="100">
          <template #default="{ row }">
            {{ row.current_participants || 0 }} / {{ row.max_participants || '不限' }}
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="90">
          <template #default="{ row }">
            <span :class="['status-tag', getStatusClass(row.status)]">{{ row.status }}</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="240" fixed="right">
          <template #default="{ row }">
            <el-button size="small" class="action-btn" @click="viewRegistrations(row)">报名记录</el-button>
            <el-button size="small" class="action-btn" @click="showEdit(row)">编辑</el-button>
            <el-button size="small" class="action-btn danger" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <el-dialog v-model="formVisible" :title="isEdit ? '编辑活动' : '创建活动'" width="600px" class="theme-dialog">
      <el-form :model="form" label-width="100px">
        <el-form-item label="活动名称" required>
          <el-input v-model="form.event_name" placeholder="请输入活动名称" />
        </el-form-item>
        <el-form-item label="活动类型" required>
          <el-radio-group v-model="form.event_type">
            <el-radio value="online">线上</el-radio>
            <el-radio value="offline">线下</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="分类">
          <el-select v-model="form.category" style="width: 100%">
            <el-option label="留学讲座" value="留学讲座" />
            <el-option label="语言培训" value="语言培训" />
            <el-option label="文化交流" value="文化交流" />
            <el-option label="招生说明会" value="招生说明会" />
            <el-option label="其他" value="其他" />
          </el-select>
        </el-form-item>
        <el-form-item label="开始时间" required>
          <el-date-picker v-model="form.start_time" type="datetime" value-format="YYYY-MM-DD HH:mm:ss" placeholder="选择开始时间" style="width: 100%" />
        </el-form-item>
        <el-form-item label="结束时间" required>
          <el-date-picker v-model="form.end_time" type="datetime" value-format="YYYY-MM-DD HH:mm:ss" placeholder="选择结束时间" style="width: 100%" />
        </el-form-item>
        <el-form-item label="地点">
          <el-input v-model="form.location" placeholder="线下活动填写地点" />
        </el-form-item>
        <el-form-item label="主讲人">
          <el-input v-model="form.speaker" placeholder="主讲人姓名" />
        </el-form-item>
        <el-form-item label="最大人数">
          <el-input-number v-model="form.max_participants" :min="0" style="width: 100%" />
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="form.status" style="width: 100%">
            <el-option label="未开始" value="未开始" />
            <el-option label="进行中" value="进行中" />
            <el-option label="已结束" value="已结束" />
            <el-option label="已取消" value="已取消" />
          </el-select>
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="form.description" type="textarea" :rows="4" placeholder="活动描述" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="formVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSave">{{ isEdit ? '保存' : '创建' }}</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="regVisible" title="报名列表" width="700px" class="theme-dialog">
      <el-table :data="registrations" style="width: 100%" empty-text="暂无报名">
        <el-table-column prop="customer_name" label="姓名" width="100" />
        <el-table-column prop="phone" label="手机号" width="130" />
        <el-table-column prop="email" label="邮箱" width="180" show-overflow-tooltip />
        <el-table-column prop="wechat" label="微信" width="130" />
        <el-table-column prop="status" label="状态" width="80" />
        <el-table-column prop="create_time" label="报名时间" width="170" />
      </el-table>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import request from '@/api/request'

const showCreate = ref(false)
const events = ref<any[]>([])
const registrations = ref<any[]>([])
const formVisible = ref(false)
const isEdit = ref(false)
const regVisible = ref(false)
const editId = ref<number | null>(null)
const form = ref<any>({
  event_name: '', event_type: 'online', category: '', start_time: '',
  end_time: '', location: '', speaker: '', max_participants: null,
  status: '未开始', description: '',
})

function getStatusClass(status: string) {
  const map: Record<string, string> = { '未开始': 'status-info', '进行中': 'status-success', '已结束': 'status-warning', '已取消': 'status-danger' }
  return map[status] || 'status-info'
}

function formatDate(d: string) {
  if (!d) return ''
  const dt = new Date(d)
  const pad = (n: number) => String(n).padStart(2, '0')
  return `${pad(dt.getMonth() + 1)}/${pad(dt.getDate())} ${pad(dt.getHours())}:${pad(dt.getMinutes())}`
}

async function fetchData() {
  const res = await request.get('/events', { params: { page: 1, page_size: 100 } })
  events.value = res.data.list
}

function showEdit(row: any) {
  isEdit.value = true
  editId.value = row.id
  form.value = { ...row }
  formVisible.value = true
}

async function handleSave() {
  if (isEdit.value) {
    await request.put(`/events/${editId.value}`, form.value)
    ElMessage.success('更新成功')
  } else {
    await request.post('/events', form.value)
    ElMessage.success('创建成功')
  }
  formVisible.value = false
  fetchData()
}

async function handleDelete(row: any) {
  try {
    await ElMessageBox.confirm(`确定删除活动「${row.event_name}」吗？`, '提示')
    await request.delete(`/events/${row.id}`)
    ElMessage.success('删除成功')
    fetchData()
  } catch {}
}

async function viewRegistrations(row: any) {
  const res = await request.get(`/events/${row.id}/registrations`)
  registrations.value = res.data.list
  regVisible.value = true
}

onMounted(fetchData)
</script>

<style scoped>
.events-page { max-width: 1200px; margin: 0 auto; }
.page-toolbar { display: flex; align-items: center; justify-content: space-between; margin-bottom: 20px; }
.page-title { font-size: 20px; font-weight: 600; color: var(--text-primary); margin: 0; }
.table-card { background: var(--bg-card); border-radius: var(--radius); border: 1px solid var(--border-color); overflow: hidden; }
.table-card :deep(.el-table) { background: transparent; color: var(--text-primary); }
.table-card :deep(.el-table th.el-table__cell) { background: rgba(0,0,0,0.02); color: var(--text-secondary); font-weight: 600; border-bottom: 1px solid var(--border-color); }
.table-card :deep(.el-table td.el-table__cell) { background: transparent; border-bottom: 1px solid var(--border-subtle); }
.table-card :deep(.el-table tr:hover td.el-table__cell) { background: rgba(6,182,212,0.02); }
.table-card :deep(.el-table__inner-wrapper::before) { display: none; }

.type-tag { padding: 2px 8px; border-radius: 4px; font-size: 12px; background: rgba(6,182,212,0.1); color: var(--primary); }
.status-tag { display: inline-block; padding: 2px 10px; border-radius: 4px; font-size: 12px; font-weight: 500; }
.status-success { background: rgba(16,185,129,0.1); color: #10b981; }
.status-warning { background: rgba(245,158,11,0.1); color: #f59e0b; }
.status-info { background: rgba(59,130,246,0.1); color: #3b82f6; }
.status-danger { background: rgba(239,68,68,0.1); color: #ef4444; }

.action-btn { background: transparent; color: var(--primary); border: 1px solid rgba(6,182,212,0.2); border-radius: 6px; }
.action-btn:hover { background: rgba(6,182,212,0.06); color: var(--primary-dark); }
.action-btn.danger { color: var(--danger); border-color: rgba(239,68,68,0.2); }
.action-btn.danger:hover { background: rgba(239,68,68,0.06); }

.theme-dialog :deep(.el-dialog) { background: var(--bg-card); border: 1px solid var(--border-color); border-radius: var(--radius); }
.theme-dialog :deep(.el-dialog__title) { color: var(--text-primary); }
.theme-dialog :deep(.el-dialog__body) { color: var(--text-secondary); }
.theme-dialog :deep(.el-input__wrapper), .theme-dialog :deep(.el-textarea__inner), .theme-dialog :deep(.el-select__wrapper) { background: rgba(0,0,0,0.02); border: 1px solid var(--border-color); box-shadow: none; border-radius: 8px; color: var(--text-primary); }
</style>
