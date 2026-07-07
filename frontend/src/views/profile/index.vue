<template>
  <div class="profile-page">
    <div v-loading="loading" class="profile-wrap">
      <div class="profile-header">
        <div class="avatar-wrap">
          <div class="avatar-circle">{{ displayName[0] }}</div>
        </div>
        <div class="header-info">
          <div class="header-name">{{ profile?.real_name || profile?.username }}</div>
          <el-tag :type="tagType" size="small">{{ profile?.user_type }}</el-tag>
          <div class="header-bio" v-if="profile?.bio">{{ profile.bio }}</div>
          <div class="header-meta">注册时间：{{ formatTime(profile?.create_time) }}</div>
        </div>
      </div>

      <el-row :gutter="16" class="stats-row">
        <el-col :xs="12" :sm="6" v-for="s in stats" :key="s.label">
          <div class="stat-card">
            <div class="stat-value">{{ s.value }}</div>
            <div class="stat-label">{{ s.label }}</div>
          </div>
        </el-col>
      </el-row>

      <el-row :gutter="16" class="content-row">
        <el-col :xs="24" :md="14">
          <el-card shadow="never" class="section-card">
            <template #header>
              <div class="card-header-row">
                <span>基本信息</span>
                <el-button text type="primary" @click="editing = !editing">
                  {{ editing ? '取消' : '编辑' }}
                </el-button>
              </div>
            </template>
            <el-form :model="form" label-width="80px">
              <el-form-item label="用户名">
                <span>{{ profile?.username }}</span>
              </el-form-item>
              <el-form-item label="真实姓名">
                <el-input v-if="editing" v-model="form.real_name" />
                <span v-else>{{ profile?.real_name }}</span>
              </el-form-item>
              <el-form-item label="手机号">
                <el-input v-if="editing" v-model="form.phone" />
                <span v-else>{{ profile?.phone }}</span>
              </el-form-item>
              <el-form-item label="邮箱">
                <el-input v-if="editing" v-model="form.email" />
                <span v-else>{{ profile?.email }}</span>
              </el-form-item>
              <el-form-item label="性别">
                <el-select v-if="editing" v-model="form.gender" style="width:100%">
                  <el-option label="男" value="男" />
                  <el-option label="女" value="女" />
                  <el-option label="保密" value="保密" />
                </el-select>
                <span v-else>{{ profile?.gender || '未设置' }}</span>
              </el-form-item>
              <el-form-item label="简介">
                <el-input v-if="editing" v-model="form.bio" type="textarea" :rows="2" maxlength="200" />
                <span v-else>{{ profile?.bio || '未设置' }}</span>
              </el-form-item>
              <el-form-item v-if="profile?.student_no" label="学号">
                <span>{{ profile.student_no }}</span>
              </el-form-item>
              <el-form-item v-if="profile?.education" label="学历">
                <span>{{ profile.education }}</span>
              </el-form-item>
              <el-form-item v-if="profile?.target_country" label="意向国家">
                <span>{{ profile.target_country }}</span>
              </el-form-item>
              <el-form-item v-if="editing">
                <el-button type="primary" :loading="saving" @click="handleSave">保存</el-button>
              </el-form-item>
            </el-form>
          </el-card>

          <el-card shadow="never" class="section-card" style="margin-top:16px">
            <template #header>
              <div class="card-header-row">
                <span>修改密码</span>
              </div>
            </template>
            <el-form :model="pwdForm" label-width="100px">
              <el-form-item label="旧密码">
                <el-input v-model="pwdForm.old_password" type="password" show-password />
              </el-form-item>
              <el-form-item label="新密码">
                <el-input v-model="pwdForm.new_password" type="password" show-password />
              </el-form-item>
              <el-form-item>
                <el-button type="primary" :loading="pwdLoading" @click="handleChangePwd">确认修改</el-button>
              </el-form-item>
            </el-form>
          </el-card>
        </el-col>

        <el-col :xs="24" :md="10">
          <el-card shadow="never" class="section-card">
            <template #header>
              <div class="card-header-row">
                <span>最近动态</span>
              </div>
            </template>
            <div v-if="activities.length" class="activity-list">
              <div v-for="a in activities" :key="a.time" class="activity-item">
                <div class="activity-dot" :class="'ad-' + a.type"></div>
                <div class="activity-body">
                  <span class="activity-text">{{ a.content }}</span>
                  <span class="activity-time">{{ formatRelative(a.time) }}</span>
                </div>
              </div>
            </div>
            <el-empty v-else description="暂无动态" :image-size="60" />
          </el-card>

          <el-card shadow="never" class="section-card" style="margin-top:16px">
            <template #header>
              <div class="card-header-row">
                <span>快捷入口</span>
              </div>
            </template>
            <div class="quick-grid">
              <div class="quick-item" @click="router.push('/admin/social/forum')">
                <el-icon size="20"><ChatDotSquare /></el-icon>
                <span>我的帖子</span>
              </div>
              <div class="quick-item" @click="router.push('/admin/social/friends')">
                <el-icon size="20"><UserFilled /></el-icon>
                <span>我的好友</span>
              </div>
              <div class="quick-item" @click="router.push('/admin/student/feedback')">
                <el-icon size="20"><ChatDotSquare /></el-icon>
                <span>我的反馈</span>
              </div>
              <div class="quick-item" @click="router.push('/admin/student/progress')">
                <el-icon size="20"><Timer /></el-icon>
                <span>进度追踪</span>
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ChatDotSquare, UserFilled, Timer } from '@element-plus/icons-vue'
import request from '@/api/request'

const router = useRouter()
const loading = ref(false)
const saving = ref(false)
const editing = ref(false)
const profile = ref<any>(null)
const activities = ref<any[]>([])

const form = ref({ real_name: '', phone: '', email: '', gender: '', bio: '' })
const pwdForm = ref({ old_password: '', new_password: '' })
const pwdLoading = ref(false)

const displayName = computed(() => profile.value?.real_name || profile.value?.username || '?')

const tagType = computed(() => {
  const map: Record<string, string> = { ADMIN: 'danger', EMPLOYEE: 'warning', STUDENT: 'success', VISITOR: 'info' }
  return map[profile.value?.user_type] || 'info'
})

const stats = computed(() => [
  { label: '帖子', value: profile.value?.stats?.post_count || 0 },
  { label: '好友', value: profile.value?.stats?.friend_count || 0 },
  { label: '未读消息', value: profile.value?.stats?.unread_count || 0 },
  { label: '日报', value: profile.value?.stats?.daily_report_count || 0 },
])

function formatTime(t: string) {
  if (!t) return '-'
  const d = new Date(t)
  return `${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`
}

function formatRelative(t: string) {
  if (!t) return ''
  const diff = Math.floor((Date.now() - new Date(t).getTime()) / 1000)
  if (diff < 60) return '刚刚'
  if (diff < 3600) return `${Math.floor(diff/60)}分钟前`
  if (diff < 86400) return `${Math.floor(diff/3600)}小时前`
  return `${Math.floor(diff/86400)}天前`
}

async function fetchProfile() {
  loading.value = true
  try {
    const res = await request.get('/profile')
    profile.value = res.data
    form.value = {
      real_name: res.data.real_name || '',
      phone: res.data.phone || '',
      email: res.data.email || '',
      gender: res.data.gender || '',
      bio: res.data.bio || '',
    }
  } catch { /* ignore */ } finally { loading.value = false }
}

async function fetchActivity() {
  try {
    const res = await request.get('/profile/activity')
    activities.value = res.data || []
  } catch { /* ignore */ }
}

async function handleSave() {
  saving.value = true
  try {
    await request.put('/profile', form.value)
    ElMessage.success('保存成功')
    editing.value = false
    fetchProfile()
  } catch { ElMessage.error('保存失败') } finally { saving.value = false }
}

async function handleChangePwd() {
  if (!pwdForm.value.old_password || !pwdForm.value.new_password) {
    ElMessage.warning('请填写完整')
    return
  }
  pwdLoading.value = true
  try {
    await request.put('/password', pwdForm.value)
    ElMessage.success('密码修改成功')
    pwdForm.value = { old_password: '', new_password: '' }
  } catch (e: any) {
    ElMessage.error(e.response?.data?.detail || '修改失败')
  } finally { pwdLoading.value = false }
}

onMounted(() => { fetchProfile(); fetchActivity() })
</script>

<style scoped>
.profile-page { max-width: 1000px; margin: 0 auto; }
.profile-header { display: flex; align-items: center; gap: 24px; background: var(--bg-card); border-radius: 16px; border: 1px solid var(--border-color); padding: 32px; margin-bottom: 20px; }
.avatar-circle { width: 80px; height: 80px; border-radius: 50%; background: linear-gradient(135deg, #1E40AF, #D97706); color: #fff; display: flex; align-items: center; justify-content: center; font-size: 32px; font-weight: 700; flex-shrink: 0; }
.header-info { flex: 1; }
.header-name { font-size: 24px; font-weight: 700; color: var(--text-primary); margin-bottom: 6px; }
.header-bio { font-size: 13px; color: var(--text-muted); margin-top: 6px; }
.header-meta { font-size: 12px; color: var(--text-muted); margin-top: 4px; }
.stats-row { margin-bottom: 20px; }
.stat-card { background: var(--bg-card); border: 1px solid var(--border-color); border-radius: 12px; padding: 20px; text-align: center; transition: all .2s; }
.stat-card:hover { border-color: var(--primary); box-shadow: 0 4px 16px var(--primary-glow); }
.stat-value { font-size: 28px; font-weight: 700; background: var(--primary-gradient); -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text; }
.stat-label { font-size: 13px; color: var(--text-muted); margin-top: 4px; }
.content-row { display: flex; flex-wrap: wrap; }
.section-card { border-radius: 12px; height: 100%; }
.section-card :deep(.el-card__header) { padding: 14px 20px; border-bottom: 1px solid var(--border-color); }
.section-card :deep(.el-card__body) { padding: 20px; }
.card-header-row { display: flex; justify-content: space-between; align-items: center; font-weight: 600; font-size: 15px; }
.activity-list { display: flex; flex-direction: column; gap: 14px; }
.activity-item { display: flex; gap: 12px; align-items: flex-start; }
.activity-dot { width: 8px; height: 8px; border-radius: 50%; margin-top: 5px; flex-shrink: 0; }
.ad-post { background: var(--primary); }
.ad-feed { background: var(--success); }
.ad-comment { background: var(--warning); }
.ad-feedback { background: var(--danger); }
.activity-body { flex: 1; min-width: 0; }
.activity-text { font-size: 13px; color: var(--text-primary); display: block; line-height: 1.5; }
.activity-time { font-size: 11px; color: var(--text-muted); margin-top: 2px; display: block; }
.quick-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.quick-item { display: flex; align-items: center; gap: 10px; padding: 14px; border-radius: 10px; border: 1px solid var(--border-color); cursor: pointer; transition: all .2s; color: var(--text-secondary); background: rgba(255,255,255,0.02); }
.quick-item:hover { border-color: var(--primary); color: var(--primary); background: var(--primary-bg); transform: translateY(-2px); }
</style>
