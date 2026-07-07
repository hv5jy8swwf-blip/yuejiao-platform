<template>
  <div class="projects-page">
    <div class="page-toolbar">
      <h2 class="page-title">课程项目</h2>
      <div class="toolbar-right">
        <el-select v-model="filterCountry" placeholder="目标国家" clearable style="width: 140px" @change="fetchData">
          <el-option label="德国" value="德国" />
          <el-option label="新加坡" value="新加坡" />
          <el-option label="英国" value="英国" />
          <el-option label="澳大利亚" value="澳大利亚" />
          <el-option label="美国" value="美国" />
          <el-option label="中国" value="中国" />
        </el-select>
        <el-select v-model="filterCategory" placeholder="项目类别" clearable style="width: 140px" @change="fetchData">
          <el-option label="双元制" value="双元制" />
          <el-option label="留学" value="留学" />
          <el-option label="语言培训" value="语言培训" />
          <el-option label="研学" value="研学" />
        </el-select>
        <el-input v-model="keyword" placeholder="搜索项目" clearable style="width: 180px" @clear="fetchData" @keyup.enter="fetchData">
          <template #prefix><el-icon><Search /></el-icon></template>
        </el-input>
      </div>
    </div>

    <div v-if="loading" class="loading-wrapper">
      <el-skeleton :rows="4" animated />
    </div>

    <div v-else class="project-grid">
      <div v-for="p in projects" :key="p.id" class="project-card" @click="showDetail(p)">
        <div class="card-top">
          <div class="card-icon" :style="{ background: getCountryGradient(p.country) }">
            <span>{{ getCountryEmoji(p.country) }}</span>
          </div>
          <div class="card-info">
            <div class="card-title">{{ p.project_name }}</div>
            <div class="card-meta">
              <span class="meta-tag">{{ p.category }}</span>
              <span class="meta-tag">{{ p.country }}</span>
              <span v-if="p.duration" class="meta-tag">{{ p.duration }}</span>
            </div>
          </div>
        </div>
        <div class="card-desc">{{ p.description || '暂无描述' }}</div>
        <div class="card-footer">
          <span v-if="p.price" class="card-price">¥{{ formatPrice(p.price) }}</span>
          <span v-else class="card-price price-free">免费咨询</span>
          <el-button size="small" class="detail-btn">查看详情</el-button>
        </div>
      </div>
    </div>

    <el-empty v-if="!loading && projects.length === 0" description="暂无课程项目" />

    <el-dialog v-model="detailVisible" title="项目详情" width="650px" class="theme-dialog">
      <div v-if="detail" class="detail-wrapper">
        <div class="detail-header">
          <div class="detail-icon" :style="{ background: getCountryGradient(detail.country) }">
            <span>{{ getCountryEmoji(detail.country) }}</span>
          </div>
          <div class="detail-title">
            <h3>{{ detail.project_name }}</h3>
            <div class="detail-meta">
              <span>{{ detail.category }} · {{ detail.country }}</span>
              <span v-if="detail.duration"> · {{ detail.duration }}</span>
            </div>
          </div>
        </div>
        <div v-if="detail.price" class="detail-price">费用参考：¥{{ formatPrice(detail.price) }}</div>
        <div class="detail-section">
          <div class="section-label">项目介绍</div>
          <div class="section-content">{{ detail.description || '暂无' }}</div>
        </div>
        <div class="detail-section" v-if="detail.target_audience">
          <div class="section-label">适合人群</div>
          <div class="section-content">{{ detail.target_audience }}</div>
        </div>
        <div class="detail-section" v-if="detail.features && detail.features.length">
          <div class="section-label">项目特色</div>
          <ul class="feature-list">
            <li v-for="(f, i) in detail.features" :key="i">{{ f }}</li>
          </ul>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { Search } from '@element-plus/icons-vue'
import request from '@/api/request'

const projects = ref<any[]>([])
const detail = ref<any>(null)
const detailVisible = ref(false)
const loading = ref(false)
const keyword = ref('')
const filterCountry = ref('')
const filterCategory = ref('')

function getCountryEmoji(country: string) {
  const map: Record<string, string> = { '德国': '🇩🇪', '新加坡': '🇸🇬', '英国': '🇬🇧', '澳大利亚': '🇦🇺', '美国': '🇺🇸', '中国': '🇨🇳' }
  return map[country] || '🌍'
}

function getCountryGradient(country: string) {
  const map: Record<string, string> = { '德国': 'linear-gradient(135deg,#f59e0b,#d97706)', '新加坡': 'linear-gradient(135deg,#ef4444,#dc2626)', '英国': 'linear-gradient(135deg,#3b82f6,#2563eb)', '澳大利亚': 'linear-gradient(135deg,#10b981,#059669)', '美国': 'linear-gradient(135deg,#6366f1,#4f46e5)', '中国': 'linear-gradient(135deg,#ec4899,#db2777)' }
  return map[country] || 'linear-gradient(135deg,#8b5cf6,#6d28d9)'
}

function formatPrice(price: number) {
  if (price >= 10000) return (price / 10000).toFixed(1) + '万'
  return price.toLocaleString()
}

async function fetchData() {
  loading.value = true
  const params: any = {}
  if (filterCountry.value) params.country = filterCountry.value
  if (filterCategory.value) params.category = filterCategory.value
  if (keyword.value) params.keyword = keyword.value
  const res = await request.get('/course-projects', { params })
  projects.value = res.data
  loading.value = false
}

async function showDetail(p: any) {
  const res = await request.get(`/course-projects/${p.id}`)
  detail.value = res.data
  detailVisible.value = true
}

onMounted(fetchData)
</script>

<style scoped>
.projects-page { max-width: 1200px; margin: 0 auto; }
.page-toolbar { display: flex; align-items: center; justify-content: space-between; margin-bottom: 20px; flex-wrap: wrap; gap: 12px; }
.page-title { font-size: 20px; font-weight: 600; color: var(--text-primary); margin: 0; }
.toolbar-right { display: flex; gap: 10px; align-items: center; }
.toolbar-right :deep(.el-input__wrapper), .toolbar-right :deep(.el-select__wrapper) { background: var(--bg-card); border: 1px solid var(--border-color); box-shadow: none; border-radius: 8px; }
.toolbar-right :deep(.el-input__inner) { color: var(--text-primary); }

.project-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(340px, 1fr)); gap: 16px; }

.project-card { background: var(--bg-card); border: 1px solid var(--border-color); border-radius: var(--radius); padding: 20px; cursor: pointer; transition: var(--transition); }
.project-card:hover { border-color: var(--primary); box-shadow: 0 4px 16px rgba(6,182,212,0.1); transform: translateY(-2px); }

.card-top { display: flex; gap: 14px; margin-bottom: 14px; }
.card-icon { width: 48px; height: 48px; border-radius: 12px; display: flex; align-items: center; justify-content: center; font-size: 22px; flex-shrink: 0; }
.card-info { flex: 1; min-width: 0; }
.card-title { font-size: 16px; font-weight: 600; color: var(--text-primary); margin-bottom: 6px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.card-meta { display: flex; gap: 6px; flex-wrap: wrap; }
.meta-tag { font-size: 11px; padding: 2px 8px; border-radius: 4px; background: rgba(6,182,212,0.08); color: var(--primary); }

.card-desc { font-size: 13px; color: var(--text-secondary); line-height: 1.6; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; margin-bottom: 14px; }

.card-footer { display: flex; align-items: center; justify-content: space-between; }
.card-price { font-size: 16px; font-weight: 700; color: var(--danger); }
.price-free { color: var(--success); font-size: 13px; font-weight: 500; }
.detail-btn { background: transparent; color: var(--primary); border: 1px solid rgba(6,182,212,0.3); border-radius: 6px; }
.detail-btn:hover { background: rgba(6,182,212,0.06); }

.loading-wrapper { padding: 40px; }

.theme-dialog :deep(.el-dialog) { background: var(--bg-card); border: 1px solid var(--border-color); border-radius: var(--radius); }
.theme-dialog :deep(.el-dialog__title) { color: var(--text-primary); }
.theme-dialog :deep(.el-dialog__body) { color: var(--text-secondary); }

.detail-wrapper { padding: 8px 0; }
.detail-header { display: flex; gap: 16px; margin-bottom: 20px; align-items: center; }
.detail-icon { width: 56px; height: 56px; border-radius: 14px; display: flex; align-items: center; justify-content: center; font-size: 26px; flex-shrink: 0; }
.detail-title h3 { margin: 0 0 6px; font-size: 20px; color: var(--text-primary); }
.detail-meta { font-size: 13px; color: var(--text-muted); }
.detail-price { font-size: 20px; font-weight: 700; color: var(--danger); margin-bottom: 20px; padding: 12px 16px; background: rgba(239,68,68,0.06); border-radius: 8px; }
.detail-section { margin-bottom: 18px; }
.section-label { font-size: 14px; font-weight: 600; color: var(--text-primary); margin-bottom: 6px; }
.section-content { font-size: 14px; color: var(--text-secondary); line-height: 1.7; white-space: pre-wrap; }
.feature-list { margin: 0; padding-left: 20px; }
.feature-list li { font-size: 14px; color: var(--text-secondary); line-height: 1.8; }
</style>
