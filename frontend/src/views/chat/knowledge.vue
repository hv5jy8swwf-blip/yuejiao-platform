<template>
  <div class="knowledge-page">
    <div class="page-header">
      <h2 class="page-title">知识库管理</h2>
      <el-button v-if="canEdit" type="primary" :icon="Refresh" :loading="importing" @click="handleImport">
        {{ importing ? '导入中...' : '重新导入' }}
      </el-button>
    </div>

    <el-row :gutter="16" class="stats-row">
      <el-col :span="6">
        <div class="stat-card">
          <div class="stat-value">{{ stats.total_docs ?? '-' }}</div>
          <div class="stat-label">文档总数</div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="stat-card">
          <div class="stat-value">{{ stats.total_chunks ?? '-' }}</div>
          <div class="stat-label">总知识片段</div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="stat-card">
          <div class="stat-value">{{ stats.chunk_count ?? '-' }}</div>
          <div class="stat-label">向量库片段</div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="stat-card">
          <div class="stat-value">ChromaDB</div>
          <div class="stat-label">向量引擎</div>
        </div>
      </el-col>
    </el-row>

    <el-card class="search-card" shadow="never">
      <div class="search-row">
        <el-input
          v-model="searchQuery"
          placeholder="输入关键词搜索知识库内容..."
          clearable
          :prefix-icon="Search"
          @keydown.enter="handleSearch"
        />
        <el-button type="primary" :icon="Search" @click="handleSearch">搜索</el-button>
      </div>
    </el-card>

    <el-card v-if="searchResults.length > 0" class="results-card" shadow="never">
      <div class="results-header">
        <span>搜索结果 ({{ searchResults.length }})</span>
        <el-button text type="primary" @click="clearSearch">清除结果</el-button>
      </div>
      <div v-for="(r, i) in searchResults" :key="i" class="result-item">
        <div class="result-source">
          <el-icon><Document /></el-icon>
          {{ r.doc_name }}
          <el-tag size="small">{{ r.category }}</el-tag>
          <span class="result-score">相似度: {{ (r.score * 100).toFixed(1) }}%</span>
        </div>
        <div class="result-content">{{ r.content }}</div>
      </div>
    </el-card>

    <el-card class="docs-card" shadow="never">
      <template #header>
        <span>文档列表</span>
      </template>
      <div v-if="!apiAvailable && !loading" class="api-unavailable">
        <el-empty :image-size="60" description="知识库服务暂不可用" />
      </div>
      <el-table v-if="apiAvailable" :data="docs" v-loading="loading" stripe>
        <el-table-column prop="doc_name" label="文档名称" min-width="200" />
        <el-table-column prop="category" label="分类" width="120">
          <template #default="{ row }">
            <el-tag>{{ row.category || '-' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="chunk_count" label="片段数" width="80" align="center" />
        <el-table-column prop="status" label="状态" width="90" align="center">
          <template #default="{ row }">
            <el-tag :type="row.status === '已完成' ? 'success' : 'warning'" size="small">
              {{ row.status }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="create_time" label="导入时间" width="170">
          <template #default="{ row }">
            {{ formatTime(row.create_time) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="80" align="center" v-if="canEdit">
          <template #default="{ row }">
            <el-popconfirm title="确定删除此文档？" @confirm="handleDelete(row.id)">
              <template #reference>
                <el-button text type="danger" :icon="Delete" />
              </template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>
      <div class="pagination-wrap">
        <el-pagination
          v-model:current-page="page"
          v-model:page-size="pageSize"
          :total="total"
          layout="prev, pager, next, total"
          small
          @current-change="loadDocs"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { computed } from 'vue'
import { Refresh, Search, Delete, Document } from '@element-plus/icons-vue'
import request from '@/api/request'
import { useUserStore } from '@/store'
const userStore = useUserStore()
const canEdit = computed(() => userStore.userType === 'EMPLOYEE' || userStore.userType === 'ADMIN')
const apiAvailable = ref(true)

const loading = ref(false)
const importing = ref(false)
const docs = ref<any[]>([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(10)
const searchQuery = ref('')
const searchResults = ref<any[]>([])
const stats = reactive({
  total_docs: null as number | null,
  total_chunks: null as number | null,
  chunk_count: null as number | null,
})

function formatTime(t: string) {
  if (!t) return '-'
  const d = new Date(t)
  const pad = (n: number) => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}`
}

async function loadStats() {
  try {
    const [docsRes, chromaRes] = await Promise.all([
      request.get('/knowledge/docs', { params: { page: 1, page_size: 1 } }),
      request.get('/knowledge/stats'),
    ])
    stats.total_docs = docsRes.data.total
    stats.chunk_count = chromaRes.data.chunk_count
    apiAvailable.value = true
  } catch {
    apiAvailable.value = false
  }
}

async function loadDocs() {
  loading.value = true
  try {
    const res = await request.get('/knowledge/docs', {
      params: { page: page.value, page_size: pageSize.value },
    })
    docs.value = res.data.list
    total.value = res.data.total
    apiAvailable.value = true
  } catch {
    docs.value = []
    apiAvailable.value = false
  } finally {
    loading.value = false
  }
}

async function handleImport() {
  importing.value = true
  try {
    const res = await request.post('/knowledge/import', { dir_path: 'D:\\教育服务\\知识库' })
    ElMessage.success(res.data?.message || '导入完成')
    await Promise.all([loadDocs(), loadStats()])
  } catch {
    // handled by interceptor
  } finally {
    importing.value = false
  }
}

async function handleDelete(docId: number) {
  try {
    await request.delete(`/knowledge/docs/${docId}`)
    ElMessage.success('删除成功')
    await Promise.all([loadDocs(), loadStats()])
  } catch {}
}

async function handleSearch() {
  const q = searchQuery.value.trim()
  if (!q) return
  try {
    const res = await request.get('/knowledge/search', { params: { query: q, top_k: 10 } })
    searchResults.value = res.data.results || []
  } catch {}
}

function clearSearch() {
  searchQuery.value = ''
  searchResults.value = []
}

onMounted(async () => {
  await Promise.all([loadDocs(), loadStats()])
})
</script>

<style scoped>
.knowledge-page {
  max-width: 1200px;
}

.page-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 20px;
}

.page-title {
  font-size: 22px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0;
}

.stats-row {
  margin-bottom: 20px;
}

.stat-card {
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: var(--radius);
  padding: 20px;
  text-align: center;
  transition: var(--transition);
}

.stat-card:hover {
  border-color: var(--primary);
  box-shadow: 0 4px 16px var(--primary-glow);
}

.stat-value {
  font-size: 28px;
  font-weight: 700;
  background: var(--gradient-primary);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.stat-label {
  font-size: 13px;
  color: var(--text-muted);
  margin-top: 6px;
}

.search-card {
  margin-bottom: 16px;
  background: var(--bg-card);
  border: 1px solid var(--border-color);
}

.search-row {
  display: flex;
  gap: 12px;
}

.search-row :deep(.el-input__wrapper) {
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid var(--border-color);
  box-shadow: none;
}

.search-row :deep(.el-input__wrapper:focus) {
  border-color: var(--primary);
  box-shadow: 0 0 0 3px var(--primary-glow);
}

.results-card {
  margin-bottom: 16px;
  background: var(--bg-card);
  border: 1px solid var(--border-color);
}

.results-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 12px;
}

.result-item {
  padding: 12px;
  border: 1px solid var(--border-color);
  border-radius: var(--radius-sm);
  margin-bottom: 8px;
  background: rgba(255, 255, 255, 0.02);
}

.result-item:last-child {
  margin-bottom: 0;
}

.result-source {
  font-size: 13px;
  color: var(--primary-light);
  margin-bottom: 6px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.result-score {
  font-size: 11px;
  color: var(--text-muted);
  margin-left: auto;
}

.result-content {
  font-size: 14px;
  color: var(--text-secondary);
  line-height: 1.6;
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.docs-card {
  background: var(--bg-card);
  border: 1px solid var(--border-color);
}

.docs-card :deep(.el-card__header) {
  border-bottom: 1px solid var(--border-color);
  font-size: 15px;
  font-weight: 600;
}

.pagination-wrap {
  display: flex;
  justify-content: flex-end;
  margin-top: 16px;
}
.api-unavailable {
  padding: 40px 0;
}
</style>
