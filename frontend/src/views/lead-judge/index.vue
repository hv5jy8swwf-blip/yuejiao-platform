<template>
  <div class="judge-page">
    <div class="page-toolbar">
      <h2 class="page-title">客户研判</h2>
    </div>

    <el-row :gutter="24">
      <el-col :span="10">
        <div class="input-card">
          <div class="card-header">
            <span class="card-title">📋 客户信息输入</span>
          </div>
          <el-input
            v-model="content"
            type="textarea"
            :rows="10"
            placeholder="请输入客户信息，例如：&#10;张三，19岁，高中学历，想去新加坡读本科，家里经济条件中等，英语基础一般"
          />
          <el-button type="primary" class="judge-btn" :loading="loading" @click="handleJudge">
            <el-icon><MagicStick /></el-icon> AI 研判
          </el-button>
        </div>
      </el-col>

      <el-col :span="14">
        <div v-if="result" class="result-card">
          <div class="score-section">
            <div class="score-ring">
              <svg width="100" height="100" viewBox="0 0 120 120">
                <circle cx="60" cy="60" r="52" fill="none" stroke="rgba(0,0,0,0.06)" stroke-width="8" />
                <circle cx="60" cy="60" r="52" fill="none" :stroke="scoreColor" stroke-width="8"
                  :stroke-dasharray="326.7" :stroke-dashoffset="326.7 - 326.7 * result.match_score / 100"
                  stroke-linecap="round" transform="rotate(-90 60 60)" style="transition: stroke-dashoffset 1s ease" />
                <text x="60" y="52" text-anchor="middle" :fill="scoreTextColor" font-size="28" font-weight="bold">{{ result.match_score }}</text>
                <text x="60" y="72" text-anchor="middle" fill="#94A3B8" font-size="12">总评</text>
              </svg>
            </div>
            <div class="score-info">
              <div class="score-label" :style="{ color: scoreColor }">{{ result.match_result }}</div>
              <div class="customer-name">{{ result.customer_name }}</div>
            </div>
          </div>

          <div v-if="result.profile" class="profile-section">
            <div class="section-title">🧑 用户画像</div>
            <div class="profile-grid">
              <div v-for="(val, key) in result.profile" :key="key" v-show="val" class="profile-item">
                <span class="profile-key">{{ (profileLabels as any)[key] || key }}</span>
                <span class="profile-val">{{ formatVal(val) }}</span>
              </div>
            </div>
          </div>

          <div v-if="result.recommended_products?.length" class="products-section">
            <div class="section-title">🎯 产品匹配</div>
            <el-row :gutter="16">
              <el-col :span="12" v-for="p in result.recommended_products" :key="p.product_name">
                <div class="product-card" :class="productClass(p)">
                  <div class="product-header">
                    <span class="product-name">{{ p.product_name }}</span>
                    <el-tag :type="productTagType(p.score)" size="small">{{ p.result }}</el-tag>
                  </div>
                  <div class="product-score-ring">
                    <svg width="72" height="72" viewBox="0 0 120 120">
                      <circle cx="60" cy="60" r="52" fill="none" stroke="rgba(0,0,0,0.06)" stroke-width="8" />
                      <circle cx="60" cy="60" r="52" fill="none" :stroke="productScoreColor(p.score)" stroke-width="8"
                        :stroke-dasharray="326.7" :stroke-dashoffset="326.7 - 326.7 * p.score / 100"
                        stroke-linecap="round" transform="rotate(-90 60 60)" style="transition: stroke-dashoffset 1s ease" />
                      <text x="60" y="55" text-anchor="middle" :fill="scoreTextColor" font-size="28" font-weight="bold">{{ p.score }}</text>
                      <text x="60" y="76" text-anchor="middle" fill="#94A3B8" font-size="11">分</text>
                    </svg>
                  </div>
                  <div v-if="p.matched_track" class="product-track">
                    <span class="track-label">匹配赛道：</span>
                    <span class="track-val">{{ p.matched_track }}</span>
                  </div>
                  <div v-if="p.track_reason" class="product-track-reason">{{ p.track_reason }}</div>
                  <div v-if="p.analysis" class="product-analysis">
                    <div class="analysis-title">维度分析</div>
                    <p class="analysis-text">{{ p.analysis }}</p>
                  </div>
                </div>
              </el-col>
            </el-row>
          </div>

          <div class="reason-section">
            <div class="section-title">📝 综合研判说明</div>
            <p class="reason-text">{{ result.judge_reason }}</p>
          </div>

          <div class="action-section">
            <el-button type="primary" :icon="Plus" @click="convertToLead">转化为客户</el-button>
          </div>
        </div>

        <div v-else class="empty-card">
          <el-empty description="输入客户信息并点击「AI 研判」开始分析" />
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { MagicStick, Plus } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { singleJudge } from '@/api/lead-judge'
import request from '@/api/request'

const content = ref('')
const loading = ref(false)
const result = ref<any>(null)

const profileLabels: Record<string, string> = {
  customer_name: '姓名',
  age: '年龄',
  gender: '性别',
  education_level: '学历',
  education_status: '就读状态',
  target_country: '意向国家',
  language_type: '语言种类',
  language_level: '语言水平',
  family_economics: '家庭经济',
  annual_budget: '年预算',
  overseas_purpose: '出国目的',
  personal_traits: '个人特质',
  has_overseas_intent: '留学意愿',
  learning_attitude: '学习态度',
  background_info: '背景信息',
}

function formatVal(val: any) {
  if (typeof val === 'boolean') return val ? '是' : '否'
  if (val === null || val === undefined) return ''
  return String(val)
}

const scoreColor = computed(() => {
  const s = result.value?.match_score || 0
  if (s >= 80) return '#34d399'
  if (s >= 60) return '#fbbf24'
  if (s >= 40) return '#f97316'
  return '#f87171'
})

const scoreTextColor = computed(() => {
  return '#1e293b'
})

function productScoreColor(score: number) {
  if (score >= 80) return '#34d399'
  if (score >= 60) return '#fbbf24'
  if (score >= 40) return '#f97316'
  return '#f87171'
}

function productTagType(score: number) {
  if (score >= 80) return 'success'
  if (score >= 60) return 'warning'
  return 'info'
}

function productClass(p: any) {
  if (p.score >= 60) return 'product-recommended'
  return ''
}

async function handleJudge() {
  if (!content.value.trim()) {
    ElMessage.warning('请输入客户信息')
    return
  }
  loading.value = true
  try {
    const res = await singleJudge({ content: content.value })
    result.value = res.data
  } catch {
    // handled by interceptor
  } finally {
    loading.value = false
  }
}

async function convertToLead() {
  if (!result.value?.id) {
    ElMessage.warning('请先进行研判')
    return
  }
  ElMessageBox.confirm('将研判结果转为意向客户？', '提示').then(async () => {
    await request.post(`/lead-judge/results/${result.value.id}/convert`)
    ElMessage.success('已转化为客户')
  }).catch(() => {})
}
</script>

<style scoped>
.judge-page { max-width: 1400px; margin: 0 auto; }
.page-toolbar { margin-bottom: 20px; }
.page-title { font-size: 20px; font-weight: 600; color: var(--text-primary); margin: 0; }

.input-card { background: var(--bg-card); border-radius: var(--radius); border: 1px solid var(--border-color); padding: 20px; }
.card-header { margin-bottom: 16px; }
.card-title { font-size: 15px; font-weight: 600; color: var(--text-primary); }
.input-card :deep(.el-textarea__inner) { background: rgba(255,255,255,0.05); border: 1px solid var(--border-color); color: var(--text-primary); border-radius: 8px; }
.judge-btn { margin-top: 16px; width: 100%; height: 44px; background: var(--accent-gradient); border: none; border-radius: 30px; font-size: 15px; font-weight: 600; letter-spacing: 2px; }

.result-card { background: var(--bg-card); border-radius: var(--radius); border: 1px solid var(--border-color); padding: 24px; }
.empty-card { background: var(--bg-card); border-radius: var(--radius); border: 1px solid var(--border-color); padding: 60px 0; }

.score-section { display: flex; align-items: center; gap: 24px; margin-bottom: 24px; padding-bottom: 20px; border-bottom: 1px solid var(--border-color); }
.score-info { flex: 1; }
.score-label { font-size: 22px; font-weight: 700; margin-bottom: 4px; }
.customer-name { font-size: 14px; color: var(--text-muted); }

.section-title { font-size: 15px; font-weight: 600; color: var(--text-primary); margin-bottom: 12px; }
.profile-section { margin-bottom: 20px; }
.profile-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
.profile-item { display: flex; justify-content: space-between; padding: 6px 12px; background: rgba(0,0,0,0.02); border-radius: 6px; font-size: 13px; }
.profile-key { color: var(--text-muted); }
.profile-val { color: var(--text-primary); font-weight: 500; }

.products-section { margin-bottom: 20px; }

.product-card { background: rgba(0,0,0,0.02); border: 1px solid var(--border-color); border-radius: 10px; padding: 16px; height: 100%; display: flex; flex-direction: column; }
.product-card.product-recommended { border-color: var(--primary); background: var(--primary-bg); }
.product-header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 12px; }
.product-name { font-size: 14px; font-weight: 700; color: var(--text-primary); }
.product-score-ring { text-align: center; margin-bottom: 12px; }
.product-track { font-size: 13px; margin-bottom: 6px; }
.track-label { color: var(--text-muted); }
.track-val { color: var(--primary); font-weight: 600; }
.product-track-reason { font-size: 12px; color: var(--text-secondary); margin-bottom: 8px; line-height: 1.5; padding: 6px 8px; background: rgba(0,0,0,0.02); border-radius: 6px; }
.product-analysis { margin-top: auto; }
.analysis-title { font-size: 12px; font-weight: 600; color: var(--text-muted); margin-bottom: 4px; }
.analysis-text { font-size: 12px; color: var(--text-secondary); line-height: 1.6; margin: 0; }

.reason-section { margin-bottom: 20px; }
.reason-text { font-size: 14px; color: var(--text-secondary); line-height: 1.7; margin: 0; padding: 12px; background: rgba(0,0,0,0.02); border-radius: 8px; }

.action-section { padding-top: 16px; border-top: 1px solid var(--border-color); }
</style>
