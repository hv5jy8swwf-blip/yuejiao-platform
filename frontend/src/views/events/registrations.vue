<template>
  <div class="events-page">
    <div class="page-toolbar">
      <h2 class="page-title">报名管理</h2>
      <el-input v-model="keyword" placeholder="搜索姓名/手机号" clearable style="width: 200px">
        <template #prefix><el-icon><Search /></el-icon></template>
      </el-input>
    </div>

    <div class="table-card">
      <el-table :data="registrations" style="width: 100%" empty-text="暂无报名记录">
        <el-table-column prop="event_name" label="活动名称" min-width="180" />
        <el-table-column prop="customer_name" label="姓名" width="100" />
        <el-table-column prop="phone" label="手机号" width="130" />
        <el-table-column prop="email" label="邮箱" width="180" show-overflow-tooltip />
        <el-table-column prop="wechat" label="微信" width="120" />
        <el-table-column prop="status" label="状态" width="80">
          <template #default="{ row }">
            <span class="status-tag status-success">{{ row.status }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="create_time" label="报名时间" width="170" />
      </el-table>

      <div class="pagination-wrapper" v-if="total > 0">
        <el-pagination v-model:current-page="page" :page-size="pageSize" :total="total" layout="total, prev, pager, next" background small />
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, watch, onMounted } from 'vue'
import { Search } from '@element-plus/icons-vue'
import request from '@/api/request'

const registrations = ref<any[]>([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(20)
const keyword = ref('')

async function fetchData() {
  const params: any = { page: page.value, page_size: pageSize.value }
  if (keyword.value) params.keyword = keyword.value
  const res = await request.get('/events/registrations/all', { params })
  registrations.value = res.data.list
  total.value = res.data.total
}

watch([page, keyword], fetchData)
onMounted(fetchData)
</script>

<style scoped>
.events-page { max-width: 1200px; margin: 0 auto; }
.page-toolbar { display: flex; align-items: center; justify-content: space-between; margin-bottom: 20px; }
.page-title { font-size: 20px; font-weight: 600; color: var(--text-primary); margin: 0; }
.page-toolbar :deep(.el-input__wrapper) { background: rgba(0,0,0,0.02); border: 1px solid var(--border-color); box-shadow: none; border-radius: 8px; }
.page-toolbar :deep(.el-input__inner) { color: var(--text-primary); }
.page-toolbar :deep(.el-input__prefix) { color: var(--text-muted); }
.table-card { background: var(--bg-card); border-radius: var(--radius); border: 1px solid var(--border-color); overflow: hidden; }
.table-card :deep(.el-table) { background: transparent; color: var(--text-primary); }
.table-card :deep(.el-table th.el-table__cell) { background: rgba(0,0,0,0.02); color: var(--text-secondary); font-weight: 600; border-bottom: 1px solid var(--border-color); }
.table-card :deep(.el-table td.el-table__cell) { background: transparent; border-bottom: 1px solid var(--border-subtle); }
.table-card :deep(.el-table tr:hover td.el-table__cell) { background: rgba(6,182,212,0.02); }
.table-card :deep(.el-table__inner-wrapper::before) { display: none; }
.status-tag { display: inline-block; padding: 2px 10px; border-radius: 4px; font-size: 12px; font-weight: 500; }
.status-success { background: rgba(16,185,129,0.1); color: #10b981; }
.pagination-wrapper { display: flex; justify-content: center; padding: 16px; }
.pagination-wrapper :deep(.el-pagination.is-background .el-pager li) { background: rgba(0,0,0,0.03); color: var(--text-secondary); border-radius: 6px; }
.pagination-wrapper :deep(.el-pagination.is-background .el-pager li.is-active) { background: var(--gradient-primary); color: #fff; }
.pagination-wrapper :deep(.el-pagination button) { background: rgba(0,0,0,0.03); color: var(--text-secondary); border-radius: 6px; }
.pagination-wrapper :deep(.el-pagination__total) { color: var(--text-muted); }
</style>
