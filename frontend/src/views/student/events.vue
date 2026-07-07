<template>
  <div class="stu-events-page">
    <div class="page-toolbar">
      <h2 class="page-title">活动报名</h2>
    </div>

    <el-tabs v-model="activeTab" class="events-tabs">
      <el-tab-pane label="📋 可报名活动" name="available">
        <div class="section-card">
          <div v-if="loading" style="padding:40px;text-align:center;color:var(--text-muted)">加载中...</div>
          <div v-else-if="availableEvents.length === 0" class="empty-state">
            <el-empty :image-size="60" description="暂无可报名的活动" />
          </div>
          <div v-for="evt in availableEvents" :key="evt.id" class="event-card">
            <div class="event-info">
              <div class="event-name">{{ evt.event_name }}</div>
              <div class="event-meta">
                <span>🕐 {{ formatDate(evt.start_time) }} ~ {{ formatDate(evt.end_time) }}</span>
                <span v-if="evt.location"> 📍 {{ evt.location }}</span>
                <span v-if="evt.speaker"> 🎤 {{ evt.speaker }}</span>
              </div>
              <div class="event-desc" v-if="evt.description">{{ evt.description }}</div>
              <div class="event-count">
                已报名 <strong>{{ evt.current_participants }}</strong> / {{ evt.max_participants || '不限' }}
              </div>
            </div>
            <div class="event-action">
              <el-button type="primary" :disabled="evt._registered" @click="doRegister(evt)">
                {{ evt._registered ? '已报名' : '立即报名' }}
              </el-button>
            </div>
          </div>
        </div>
      </el-tab-pane>

      <el-tab-pane label="✅ 我的报名" name="mine">
        <div class="section-card">
          <div v-if="loadingMine" style="padding:40px;text-align:center;color:var(--text-muted)">加载中...</div>
          <div v-else-if="myRegistrations.length === 0" class="empty-state">
            <el-empty :image-size="60" description="暂无报名记录" />
          </div>
          <div v-for="reg in myRegistrations" :key="reg.id" class="reg-card">
            <div class="reg-info">
              <div class="reg-name">{{ reg.event_name }}</div>
              <div class="reg-meta">
                <span v-if="reg.start_time">🕐 {{ formatDate(reg.start_time) }}</span>
                <span v-if="reg.location"> 📍 {{ reg.location }}</span>
                <span> 📞 {{ reg.phone }}</span>
              </div>
            </div>
            <el-tag :type="reg.status === '已报名' ? 'success' : 'info'">{{ reg.status }}</el-tag>
          </div>
        </div>
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import request from '@/api/request'

const activeTab = ref('available')
const loading = ref(false)
const loadingMine = ref(false)
const availableEvents = ref<any[]>([])
const myRegistrations = ref<any[]>([])

function formatDate(t: string) {
  if (!t) return '--'
  const d = new Date(t)
  return `${d.getMonth() + 1}月${d.getDate()}日 ${d.getHours().toString().padStart(2, '0')}:${d.getMinutes().toString().padStart(2, '0')}`
}

async function fetchEvents() {
  loading.value = true
  try {
    const res = await request.get('/events', { params: { page: 1, page_size: 50 } })
    const all = res.data?.list || []
    const now = new Date()
    const myIds = new Set(myRegistrations.value.filter((r: any) => r.status === '已报名').map((r: any) => r.event_id))
    availableEvents.value = all
      .filter((e: any) => e.status !== '已结束' && e.status !== '已取消' && new Date(e.end_time || e.start_time) >= now)
      .map((e: any) => ({ ...e, _registered: myIds.has(e.id) }))
  } catch {
    availableEvents.value = []
  } finally {
    loading.value = false
  }
}

async function fetchMyRegistrations() {
  loadingMine.value = true
  try {
    const res = await request.get('/students/me/registrations', { params: { page: 1, page_size: 50 } })
    myRegistrations.value = res.data?.list || []
  } catch {
    myRegistrations.value = []
  } finally {
    loadingMine.value = false
  }
}

async function doRegister(evt: any) {
  try {
    await request.post(`/events/${evt.id}/register`, {
      customer_name: '',
      phone: '',
    })
    ElMessage.success('报名成功！')
    evt._registered = true
    evt.current_participants = (evt.current_participants || 0) + 1
    await fetchMyRegistrations()
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '报名失败')
  }
}

onMounted(async () => {
  await fetchMyRegistrations()
  await fetchEvents()
})
</script>

<style scoped>
.stu-events-page { max-width: 1000px; margin: 0 auto; }
.page-toolbar { margin-bottom: 16px; }
.page-title { font-size: 22px; font-weight: 700; color: var(--text-primary); margin: 0; }
.events-tabs { margin-top: 8px; }
.section-card {
  background: var(--bg-card);
  border-radius: var(--radius);
  border: 1px solid var(--border-color);
  overflow: hidden;
}
.empty-state { padding: 40px 0; display: flex; justify-content: center; }
.event-card {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 18px 20px;
  border-bottom: 1px solid var(--border-color);
  gap: 16px;
}
.event-card:last-child { border-bottom: none; }
.event-card:hover { background: rgba(30,64,175,0.03); }
.event-info { flex: 1; min-width: 0; }
.event-name { font-size: 16px; font-weight: 600; color: var(--text-primary); }
.event-meta { font-size: 13px; color: var(--text-muted); margin-top: 4px; display: flex; flex-wrap: wrap; gap: 12px; }
.event-desc { font-size: 13px; color: var(--text-secondary); margin-top: 6px; line-height: 1.5; }
.event-count { font-size: 12px; color: var(--text-muted); margin-top: 6px; }
.event-count strong { color: var(--primary-light); }
.event-action { flex-shrink: 0; }
.reg-card {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 20px;
  border-bottom: 1px solid var(--border-color);
  gap: 12px;
}
.reg-card:last-child { border-bottom: none; }
.reg-info { flex: 1; min-width: 0; }
.reg-name { font-size: 15px; font-weight: 600; color: var(--text-primary); }
.reg-meta { font-size: 13px; color: var(--text-muted); margin-top: 3px; display: flex; flex-wrap: wrap; gap: 10px; }
</style>
