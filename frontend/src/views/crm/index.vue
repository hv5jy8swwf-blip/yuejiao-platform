<template>
  <div class="crm-page">
    <div class="page-toolbar">
      <div class="toolbar-left">
        <h2 class="page-title">意向客户管理</h2>
      </div>
      <div class="toolbar-right">
        <el-input v-model="keyword" placeholder="搜索姓名/手机号" clearable style="width: 200px" @clear="onSearch" @keyup.enter="onSearch">
          <template #prefix><el-icon><Search /></el-icon></template>
        </el-input>
        <el-button :icon="MagicStick" @click="showNL2Sql = !showNL2Sql" :type="showNL2Sql ? 'primary' : 'default'">
          智能查询
        </el-button>
        <el-button type="primary" :icon="Plus" @click="showCreate = true">新增客户</el-button>
      </div>
    </div>

    <div class="filter-bar">
      <el-button text :icon="Filter" @click="showFilters = !showFilters" :class="{ active: showFilters }">
        筛选
      </el-button>
      <transition name="fade">
        <div v-if="showFilters" class="filter-row">
          <el-select v-model="filters.status" placeholder="状态" clearable @change="onFilterChange" style="width:130px">
            <el-option label="新增意向" value="新增意向" />
            <el-option label="跟进中" value="跟进中" />
            <el-option label="已签约" value="已签约" />
            <el-option label="已流失" value="已流失" />
          </el-select>
          <el-input v-model="filters.country" placeholder="意向国家" clearable style="width:140px" @change="onFilterChange" />
          <el-date-picker v-model="filters.dateRange" type="daterange" range-separator="至" start-placeholder="开始日期" end-placeholder="结束日期" value-format="YYYY-MM-DD" @change="onFilterChange" style="width:240px" />
          <el-button text @click="resetFilters">重置</el-button>
        </div>
      </transition>
    </div>

    <transition name="fade">
      <div v-if="showNL2Sql" class="nl2sql-card">
        <div class="nl2sql-header">
          <span class="nl2sql-title">🔮 自然语言查询</span>
          <span class="nl2sql-hint">用中文描述你想查的客户数据</span>
        </div>
        <div class="nl2sql-input-row">
          <el-input
            v-model="nlQuery"
            type="textarea"
            :rows="2"
            placeholder="例如：列出所有意向国家为德国的客户，按评分降序排列"
            class="nl2sql-input"
          />
          <el-button type="primary" :loading="nlLoading" @click="handleNLQuery" class="nl2sql-btn">
            查询
          </el-button>
        </div>

        <div v-if="nlResult" class="nl2sql-result">
          <div class="nl2sql-meta">
            <el-tag type="info" size="small">SQL: {{ nlResult.sql }}</el-tag>
            <el-tag v-if="!nlResult.error" type="success" size="small">共 {{ nlResult.count }} 条</el-tag>
            <el-tag v-else type="danger" size="small">查询出错</el-tag>
          </div>
          <p class="nl2sql-explanation">{{ nlResult.explanation }}</p>
          <el-table v-if="nlResult.result && nlResult.result.length" :data="nlResult.result" style="width: 100%" size="small" max-height="400" empty-text="无匹配数据">
            <el-table-column v-for="col in nlColumns" :key="col" :prop="col" :label="col" min-width="120" />
          </el-table>
        </div>
      </div>
    </transition>

    <div class="table-card">
      <el-table v-loading="loading" :data="leads" style="width: 100%" empty-text="暂无数据" @selection-change="onSelectionChange">
        <el-table-column type="selection" width="40" />
        <el-table-column prop="customer_name" label="姓名" width="110" />
        <el-table-column prop="phone" label="手机号" width="130" />
        <el-table-column prop="wechat" label="微信" width="120">
          <template #default="{ row }">
            <span class="cell-wechat">{{ row.wechat || '-' }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="education" label="学历" width="80" />
        <el-table-column prop="lead_score" label="评分" width="70" align="center">
          <template #default="{ row }">
            <span :class="['score-badge', getScoreClass(row.lead_score)]">{{ row.lead_score ?? '-' }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="target_country" label="意向国家" width="110" />
        <el-table-column prop="source" label="来源" width="80" />
        <el-table-column prop="status" label="状态" width="130">
          <template #default="{ row }">
            <el-select v-model="row.status" size="small" @change="(val: string) => handleStatusChange(row, val)" class="status-select">
              <el-option
                v-for="s in statusOptions"
                :key="s"
                :label="s"
                :value="s"
              >
                <span :class="['status-tag', getStatusClass(s)]" style="display:block;text-align:center">{{ s }}</span>
              </el-option>
            </el-select>
          </template>
        </el-table-column>
        <el-table-column prop="create_time" label="创建时间" width="170">
          <template #default="{ row }">
            <span class="cell-time">{{ row.create_time }}</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="130">
          <template #default="{ row }">
            <el-dropdown trigger="click" @command="(cmd: string) => handleAction(cmd, row)">
              <el-button size="small" class="action-btn">
                操作<el-icon class="el-icon--right"><ArrowDown /></el-icon>
              </el-button>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item command="follow"><el-icon><ChatDotSquare /></el-icon>跟进</el-dropdown-item>
                  <el-dropdown-item command="edit"><el-icon><Edit /></el-icon>编辑</el-dropdown-item>
                  <el-dropdown-item command="delete" divided><el-icon><Delete /></el-icon>删除</el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-wrapper" v-if="total > 0">
        <el-pagination
          v-model:current-page="page"
          :page-size="pageSize"
          :total="total"
          layout="total, prev, pager, next"
          background
          small
        />
      </div>
    </div>

    <el-dialog v-model="showCreate" title="新增客户" width="500px" class="theme-dialog">
      <el-form :model="createForm" label-width="100px">
        <el-form-item label="姓名" required>
          <el-input v-model="createForm.customer_name" />
        </el-form-item>
        <el-form-item label="手机号" required>
          <el-input v-model="createForm.phone" />
        </el-form-item>
        <el-form-item label="学历">
          <el-input v-model="createForm.education" />
        </el-form-item>
        <el-form-item label="意向国家">
          <el-input v-model="createForm.target_country" />
        </el-form-item>
        <el-form-item label="来源">
          <el-input v-model="createForm.source" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreate = false">取消</el-button>
        <el-button type="primary" @click="handleCreate">确认</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="showAiCreate" title="AI 智能创建客户" width="520px" class="theme-dialog">
      <el-form :model="aiCreateForm" label-width="100px">
        <el-form-item label="客户描述" required>
          <el-input v-model="aiCreateForm.description" type="textarea" :rows="5" placeholder="用自然语言描述客户信息，例如：张三，男，25岁，本科学历，意向申请德国慕尼黑大学计算机硕士，手机号13800138000。已在微信上初步沟通，意向较强。" />
        </el-form-item>
        <p class="ai-create-hint">AI 将自动提取姓名、手机号、学历、意向国家、意向项目等信息并创建客户</p>
      </el-form>
      <template #footer>
        <el-button @click="showAiCreate = false">取消</el-button>
        <el-button type="primary" :loading="aiCreateLoading" @click="handleAiCreate">AI 创建</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="showEdit" title="编辑客户" width="500px" class="theme-dialog">
      <el-form :model="editForm" label-width="100px">
        <el-form-item label="姓名">
          <el-input v-model="editForm.customer_name" />
        </el-form-item>
        <el-form-item label="手机号">
          <el-input v-model="editForm.phone" />
        </el-form-item>
        <el-form-item label="学历">
          <el-input v-model="editForm.education" />
        </el-form-item>
        <el-form-item label="意向国家">
          <el-input v-model="editForm.target_country" />
        </el-form-item>
        <el-form-item label="意向项目">
          <el-input v-model="editForm.target_project" />
        </el-form-item>
        <el-form-item label="来源">
          <el-input v-model="editForm.source" />
        </el-form-item>
        <el-form-item label="背景信息">
          <el-input v-model="editForm.background_info" type="textarea" :rows="3" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showEdit = false">取消</el-button>
        <el-button type="primary" :loading="editLoading" @click="handleEditSubmit">保存</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="showFollow" title="跟进记录" width="600px" class="theme-dialog">
      <div v-if="followRecords.length" class="follow-list">
        <div v-for="r in followRecords" :key="r.id" class="follow-item">
          <div class="follow-header">
            <el-tag size="small">{{ r.follow_type }}</el-tag>
            <span class="follow-time">{{ r.create_time }}</span>
          </div>
          <p class="follow-content">{{ r.content }}</p>
          <div v-if="r.next_follow_time" class="follow-next">
            下次跟进：{{ r.next_follow_time }} — {{ r.next_follow_content || '' }}
          </div>
        </div>
      </div>
      <div v-else class="follow-empty">暂无跟进记录</div>
      <el-divider />
      <div class="follow-form-title">新增跟进</div>
      <el-form :model="followForm" label-width="100px">
        <el-form-item label="跟进方式" required>
          <el-select v-model="followForm.follow_type" style="width: 100%">
            <el-option label="电话" value="电话" />
            <el-option label="微信" value="微信" />
            <el-option label="面谈" value="面谈" />
          </el-select>
        </el-form-item>
        <el-form-item label="跟进内容" required>
          <el-input v-model="followForm.content" type="textarea" :rows="3" />
        </el-form-item>
        <el-form-item label="下次跟进">
          <el-date-picker v-model="followForm.next_follow_time" type="datetime" value-format="YYYY-MM-DD HH:mm" style="width: 100%" />
        </el-form-item>
        <el-form-item label="下次内容">
          <el-input v-model="followForm.next_follow_content" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showFollow = false">关闭</el-button>
        <el-button type="primary" :loading="followLoading" @click="handleFollowSubmit">提交跟进</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Search, MagicStick, Filter, Aim, ArrowDown, Edit, Delete, ChatDotSquare } from '@element-plus/icons-vue'
import request from '@/api/request'

const route = useRoute()
const leads = ref<any[]>([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(20)
const keyword = ref('')
const loading = ref(false)
const selectedIds = ref<number[]>([])

const statusFilter = ref(route.query.status as string || '')

const showFilters = ref(false)
const filters = ref({ status: '', country: '', dateRange: null as [string, string] | null })

const showCreate = ref(false)
const createForm = ref({ customer_name: '', phone: '', education: '', target_country: '', source: '' })

const showAiCreate = ref(false)
const aiCreateLoading = ref(false)
const aiCreateForm = ref({ description: '' })

const showNL2Sql = ref(false)
const nlQuery = ref('')
const nlLoading = ref(false)
const nlResult = ref<any>(null)
const nlColumns = computed(() => {
  if (nlResult.value?.result?.length) {
    return Object.keys(nlResult.value.result[0])
  }
  return []
})

const statusOptions = ['新增意向', '跟进中', '已签约', '已流失']

function getStatusClass(status: string) {
  const map: Record<string, string> = {
    '新增意向': 'status-info',
    '跟进中': 'status-warning',
    '已签约': 'status-success',
    '已流失': 'status-danger',
  }
  return map[status] || 'status-info'
}

function getScoreClass(score: number | null) {
  if (score == null) return ''
  if (score >= 80) return 'score-high'
  if (score >= 50) return 'score-mid'
  return 'score-low'
}

async function fetchData() {
  loading.value = true
  try {
    const params: any = { page: page.value, page_size: pageSize.value }
    if (keyword.value) params.keyword = keyword.value
    if (statusFilter.value) params.status = statusFilter.value
    if (filters.value.status) params.status = filters.value.status
    if (filters.value.country) params.target_country = filters.value.country
    if (filters.value.dateRange) {
      params.start_date = filters.value.dateRange[0]
      params.end_date = filters.value.dateRange[1]
    }
    const res = await request.get('/crm/leads', { params })
    leads.value = res.data.list
    total.value = res.data.total
  } finally {
    loading.value = false
  }
}

function onSearch() {
  page.value = 1
  fetchData()
}

function onFilterChange() {
  page.value = 1
  fetchData()
}

function resetFilters() {
  filters.value = { status: '', country: '', dateRange: null }
  page.value = 1
  fetchData()
}

function onSelectionChange(rows: any[]) {
  selectedIds.value = rows.map(r => r.id)
}

async function handleCreate() {
  await request.post('/crm/leads', createForm.value)
  ElMessage.success('创建成功')
  showCreate.value = false
  createForm.value = { customer_name: '', phone: '', education: '', target_country: '', source: '' }
  fetchData()
}

async function handleNLQuery() {
  if (!nlQuery.value.trim()) {
    ElMessage.warning('请输入查询内容')
    return
  }
  nlLoading.value = true
  try {
    const res = await request.post('/crm/leads/nl2sql', { query: nlQuery.value })
    nlResult.value = res.data
  } catch {
    ElMessage.error('查询失败')
  } finally {
    nlLoading.value = false
  }
}

const showEdit = ref(false)
const editLoading = ref(false)
const editForm = ref<any>({})

async function handleEdit(row: any) {
  editLoading.value = true
  try {
    const res = await request.get(`/crm/leads/${row.id}`)
    editForm.value = { ...res.data, id: row.id }
    showEdit.value = true
  } catch {
    ElMessage.error('获取客户信息失败')
  } finally {
    editLoading.value = false
  }
}

async function handleEditSubmit() {
  editLoading.value = true
  try {
    await request.put(`/crm/leads/${editForm.value.id}`, editForm.value)
    ElMessage.success('更新成功')
    showEdit.value = false
    fetchData()
  } catch {
    ElMessage.error('更新失败')
  } finally {
    editLoading.value = false
  }
}

const showFollow = ref(false)
const followLoading = ref(false)
const followRecords = ref<any[]>([])
const followForm = ref({ follow_type: '电话', content: '', next_follow_time: '', next_follow_content: '' })
const followLeadId = ref(0)

async function handleFollow(row: any) {
  followLeadId.value = row.id
  followRecords.value = []
  showFollow.value = true
  try {
    const res = await request.get(`/crm/leads/${row.id}/follow-records`)
    followRecords.value = res.data
  } catch { /* ignore */ }
}

async function handleFollowSubmit() {
  if (!followForm.value.follow_type || !followForm.value.content) {
    ElMessage.warning('请填写跟进方式和内容')
    return
  }
  followLoading.value = true
  try {
    await request.post(`/crm/leads/${followLeadId.value}/follow-records`, followForm.value)
    ElMessage.success('跟进记录已提交')
    followForm.value = { follow_type: '电话', content: '', next_follow_time: '', next_follow_content: '' }
    const res = await request.get(`/crm/leads/${followLeadId.value}/follow-records`)
    followRecords.value = res.data
  } catch {
    ElMessage.error('提交失败')
  } finally {
    followLoading.value = false
  }
}

async function handleAiCreate() {
  if (!aiCreateForm.value.description.trim()) {
    ElMessage.warning('请输入客户描述')
    return
  }
  aiCreateLoading.value = true
  try {
    await request.post('/crm/leads/ai-create', { description: aiCreateForm.value.description })
    ElMessage.success('AI 创建成功')
    showAiCreate.value = false
    aiCreateForm.value = { description: '' }
    fetchData()
  } catch {
    ElMessage.error('AI 创建失败')
  } finally {
    aiCreateLoading.value = false
  }
}

async function handleStatusChange(row: any, newStatus: string) {
  try {
    await request.put(`/crm/leads/${row.id}/status`, { status: newStatus })
    ElMessage.success('状态已更新')
  } catch {
    ElMessage.error('状态更新失败')
    fetchData()
  }
}

async function handleDelete(row: any) {
  try {
    await ElMessageBox.confirm('确定要删除该客户吗？此操作不可恢复。', '确认删除', {
      confirmButtonText: '确认',
      cancelButtonText: '取消',
      type: 'warning',
    })
    await request.delete(`/crm/leads/${row.id}`)
    ElMessage.success('删除成功')
    fetchData()
  } catch { /* cancelled or error */ }
}

function handleAction(cmd: string, row: any) {
  if (cmd === 'follow') handleFollow(row)
  else if (cmd === 'edit') handleEdit(row)
  else if (cmd === 'delete') handleDelete(row)
}

watch(page, fetchData)

onMounted(fetchData)
</script>

<style scoped>
.crm-page {
  max-width: 1200px;
  margin: 0 auto;
}

.page-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 16px;
}

.page-title {
  font-size: 20px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
}

.toolbar-right {
  display: flex;
  align-items: center;
  gap: 10px;
}

.toolbar-right :deep(.el-input__wrapper) {
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid var(--border-color);
  box-shadow: none;
  border-radius: 8px;
}

.toolbar-right :deep(.el-input__inner) {
  color: var(--text-primary);
}

.toolbar-right :deep(.el-input__prefix) {
  color: var(--text-muted);
}

.filter-bar {
  margin-bottom: 16px;
}

.filter-bar > .el-button.active {
  color: var(--primary);
}

.filter-row {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-top: 10px;
  flex-wrap: wrap;
}

.table-card {
  background: var(--bg-card);
  border-radius: var(--radius);
  border: 1px solid var(--border-color);
  padding: 0;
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

.table-card :deep(.el-table__body tr.current-row td.el-table__cell) {
  background: rgba(79, 70, 229, 0.08);
}

.table-card :deep(.el-table__inner-wrapper::before) {
  display: none;
}

.table-card :deep(.el-table__body-wrapper .el-loading-mask) {
  background: rgba(0,0,0,0.3);
  backdrop-filter: blur(2px);
}

.status-tag {
  display: inline-block;
  padding: 2px 10px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 500;
}

.status-select {
  width: 100%;
}
.status-select :deep(.el-input__wrapper) {
  background: transparent;
  box-shadow: none !important;
}
.status-select :deep(.el-input__inner) {
  text-align: center;
  font-size: 12px;
  font-weight: 500;
}

.score-badge {
  display: inline-block;
  padding: 1px 8px;
  border-radius: 10px;
  font-size: 11px;
  font-weight: 600;
}
.score-high { background: rgba(52, 211, 153, 0.15); color: #34D399; }
.score-mid  { background: rgba(251, 191, 36, 0.15); color: #F59E0B; }
.score-low  { background: rgba(248, 113, 113, 0.15); color: #EF4444; }

.cell-wechat {
  font-size: 12px;
  color: var(--text-secondary);
}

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

.pagination-wrapper :deep(.el-pagination__total) {
  color: var(--text-muted);
}

.nl2sql-card {
  background: var(--bg-card);
  border-radius: var(--radius);
  border: 1px solid var(--border-color);
  padding: 16px 20px;
  margin-bottom: 20px;
}

.nl2sql-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
}

.nl2sql-title {
  font-size: 15px;
  font-weight: 600;
  color: var(--text-primary);
}

.nl2sql-hint {
  font-size: 12px;
  color: var(--text-muted);
}

.nl2sql-input-row {
  display: flex;
  gap: 12px;
}

.nl2sql-input {
  flex: 1;
}

.nl2sql-input :deep(.el-textarea__inner) {
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid var(--border-color);
  color: var(--text-primary);
  border-radius: 8px;
}

.nl2sql-input :deep(.el-textarea__inner:focus) {
  border-color: var(--primary);
}

.nl2sql-btn {
  flex-shrink: 0;
}

.nl2sql-result {
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px solid var(--border-color);
}

.nl2sql-meta {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  margin-bottom: 8px;
}

.nl2sql-explanation {
  font-size: 13px;
  color: var(--text-secondary);
  margin: 0 0 12px 0;
  line-height: 1.6;
}

.nl2sql-result :deep(.el-table) {
  background: transparent;
  color: var(--text-primary);
}

.nl2sql-result :deep(.el-table th.el-table__cell) {
  background: rgba(0, 0, 0, 0.2);
  color: var(--text-secondary);
  font-weight: 600;
  border-bottom: 1px solid var(--border-color);
}

.nl2sql-result :deep(.el-table td.el-table__cell) {
  background: transparent;
  border-bottom: 1px solid rgba(255, 255, 255, 0.04);
}

.nl2sql-result :deep(.el-table tr:hover td.el-table__cell) {
  background: rgba(79, 70, 229, 0.04);
}

.follow-empty {
  text-align: center;
  padding: 24px 0;
  color: var(--text-muted);
  font-size: 13px;
}

.ai-create-hint {
  font-size: 12px;
  color: var(--text-muted);
  margin: -8px 0 0 100px;
  line-height: 1.5;
}

.fade-enter-active,
.fade-leave-active {
  transition: all 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
  transform: translateY(-8px);
}

.cell-time {
  padding-right: 16px;
  display: inline-block;
}

.action-btn {
  background: transparent;
  color: var(--primary-light);
  border: none;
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

.theme-dialog :deep(.el-dialog__title) {
  color: var(--text-primary);
}

.theme-dialog :deep(.el-dialog__body) {
  color: var(--text-secondary);
}

.theme-dialog :deep(.el-input__wrapper) {
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid var(--border-color);
  box-shadow: none;
  border-radius: 8px;
}

.theme-dialog :deep(.el-input__inner) {
  color: var(--text-primary);
}
</style>
