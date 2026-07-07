<template>
  <div class="progress-page">
    <div class="page-toolbar">
      <h2 class="page-title">进度追踪</h2>
    </div>

    <div v-if="loading" class="section-card" style="padding:40px;text-align:center;color:var(--text-muted)">加载中...</div>

    <div v-else-if="applications.length === 0" class="section-card empty-state">
      <el-empty :image-size="60" description="暂无申请进度数据" />
    </div>

    <div v-for="app in applications" :key="app.id" class="app-card">
      <div class="app-header">
        <div class="app-h-left">
          <span class="app-tag">{{ app.application_type }}</span>
          <div class="app-school">{{ app.target_school }}</div>
          <div class="app-major" v-if="app.target_major">{{ app.target_major }}</div>
        </div>
        <div class="app-h-right">
          <div class="ring-wrap">
            <svg width="60" height="60" viewBox="0 0 60 60">
              <circle cx="30" cy="30" r="26" fill="none" stroke="rgba(255,255,255,0.06)" stroke-width="4" />
              <circle cx="30" cy="30" r="26" fill="none" :stroke="pColor(app.stage_progress)" stroke-width="4"
                :stroke-dasharray="circ" :stroke-dashoffset="calcOff(app.stage_progress)"
                stroke-linecap="round" transform="rotate(-90 30 30)" style="transition: stroke-dashoffset 0.8s ease" />
              <text x="30" y="34" text-anchor="middle" :fill="pColor(app.stage_progress)" font-size="15" font-weight="700">{{ app.stage_progress }}</text>
            </svg>
          </div>
          <span :class="['app-status', 'as-' + app.status]">{{ app.status }}</span>
        </div>
      </div>

      <div class="app-timeline" v-if="app.stages_detail">
        <div v-for="(stage, idx) in parseStages(app.stages_detail)" :key="idx"
          :class="['tl-node', stage.done ? 'tl-done' : 'tl-pending']">
          <div class="tl-dot">
            <el-icon v-if="stage.done" :size="12" color="#fff"><Check /></el-icon>
            <span v-else class="tl-dot-inner"></span>
          </div>
          <div class="tl-body">
            <span class="tl-name">{{ stage.name }}</span>
            <span class="tl-date" v-if="stage.date">{{ stage.date }}</span>
            <span class="tl-desc" v-if="stage.desc">{{ stage.desc }}</span>
          </div>
        </div>
      </div>

      <div class="app-footer" v-if="app.expected_complete_date">
        <span class="fw-label">预计完成</span>
        <span class="fw-date">{{ app.expected_complete_date }}</span>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { Check } from '@element-plus/icons-vue'
import request from '@/api/request'

const loading = ref(true)
const applications = ref<any[]>([])
const circ = 2 * Math.PI * 26

function calcOff(p: number) { return circ - (circ * (p || 0)) / 100 }
function pColor(p: number) {
  if (p >= 80) return '#34d399'
  if (p >= 50) return '#60a5fa'
  if (p >= 25) return '#fbbf24'
  return '#f87171'
}
function parseStages(detail: any): any[] {
  if (!detail) return []
  if (Array.isArray(detail)) return detail
  try {
    const parsed = typeof detail === 'string' ? JSON.parse(detail) : detail
    return Array.isArray(parsed) ? parsed : []
  } catch { return [] }
}

async function fetchData() {
  loading.value = true
  try {
    const res = await request.get('/student/applications')
    applications.value = res.data || []
  } catch {} finally {
    loading.value = false
  }
}

onMounted(fetchData)
</script>

<style scoped>
.progress-page { max-width: 1200px; margin: 0 auto; }
.page-toolbar { display: flex; align-items: center; justify-content: space-between; margin-bottom: 20px; }
.page-title { font-size: 20px; font-weight: 600; color: var(--text-primary); margin: 0; }

.section-card { background: var(--bg-card); border-radius: var(--radius); border: 1px solid var(--border-color); overflow: hidden; }
.empty-state { padding: 60px 0; display: flex; justify-content: center; }

.app-card {
  background: var(--bg-card);
  border-radius: var(--radius);
  border: 1px solid var(--border-color);
  overflow: hidden;
  margin-bottom: 18px;
  transition: var(--transition);
}
.app-card:hover { border-color: rgba(30,64,175,0.25); box-shadow: 0 2px 12px rgba(0,0,0,0.06); }

.app-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 18px 22px;
  border-bottom: 1px solid var(--border-color);
}
.app-h-left { flex: 1; min-width: 0; }
.app-tag {
  display: inline-block;
  padding: 2px 10px;
  border-radius: 4px;
  font-size: 11px;
  font-weight: 500;
  background: rgba(30,64,175,0.08);
  color: var(--primary-light);
  margin-bottom: 6px;
}
.app-school { font-size: 17px; font-weight: 600; color: var(--text-primary); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.app-major { font-size: 13px; color: var(--text-secondary); margin-top: 3px; }
.app-h-right { text-align: center; flex-shrink: 0; margin-left: 16px; }
.ring-wrap { margin-bottom: 4px; }
.app-status {
  display: inline-block;
  padding: 2px 10px;
  border-radius: 4px;
  font-size: 11px;
  font-weight: 500;
}
.as-进行中 { background: rgba(59,130,246,0.1); color: #60a5fa; }
.as-已完成 { background: rgba(16,185,129,0.1); color: #0D9488; }
.as-已暂停 { background: rgba(245,158,11,0.1); color: #D97706; }

.app-timeline { padding: 18px 22px; }
.tl-node {
  display: flex;
  gap: 12px;
  padding-bottom: 22px;
  position: relative;
}
.tl-node:last-child { padding-bottom: 0; }
.tl-node::before {
  content: '';
  position: absolute;
  left: 14px;
  top: 30px;
  bottom: 0;
  width: 2px;
  background: var(--border-color);
}
.tl-node:last-child::before { display: none; }
.tl-node.tl-done::before { background: #0D9488; }

.tl-dot {
  width: 30px;
  height: 30px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  z-index: 1;
}
.tl-done .tl-dot { background: #0D9488; }
.tl-pending .tl-dot { background: rgba(255,255,255,0.05); border: 2px solid var(--border-color); }
.tl-dot-inner { width: 8px; height: 8px; border-radius: 50%; background: var(--border-color); }
.tl-body { flex: 1; padding-top: 4px; }
.tl-name { display: block; font-size: 14px; font-weight: 500; color: var(--text-primary); }
.tl-date { display: block; font-size: 12px; color: var(--text-muted); margin-top: 1px; }
.tl-desc { display: block; font-size: 13px; color: var(--text-secondary); margin-top: 3px; line-height: 1.5; }

.app-footer {
  padding: 10px 22px;
  border-top: 1px solid var(--border-color);
  display: flex;
  align-items: center;
  gap: 8px;
}
.fw-label { font-size: 13px; color: var(--text-muted); }
.fw-date { font-size: 13px; color: var(--text-primary); font-weight: 500; }
</style>
