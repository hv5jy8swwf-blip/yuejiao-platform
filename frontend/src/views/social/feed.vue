<template>
  <div class="feed-page">
    <div class="page-header">
      <h1 class="page-title">好友动态</h1>
    </div>

    <div class="publish-card">
      <el-input v-model="publishText" type="textarea" :rows="3" placeholder="分享你的想法..." maxlength="500" show-word-limit />
      <div class="publish-actions">
        <span class="publish-hint">{{ publishText.length }} / 500</span>
        <el-button type="primary" :loading="publishing" @click="handlePublish">发布</el-button>
      </div>
    </div>

    <div v-loading="loading" class="feed-list">
      <div v-for="f in feeds" :key="f.id" class="feed-card">
        <div class="feed-header">
          <div class="feed-avatar">{{ f.user?.real_name?.[0] || '?' }}</div>
          <div class="feed-user">
            <div class="feed-name">{{ f.user?.real_name || '未知用户' }}</div>
            <div class="feed-time">{{ formatTime(f.create_time) }}</div>
          </div>
          <el-button v-if="f.user?.id === myId" text type="danger" size="small" @click="handleDelete(f.id)">删除</el-button>
        </div>
        <div class="feed-content">{{ f.content }}</div>
        <div v-if="f.images?.length" class="feed-images">
          <el-image v-for="(img, i) in f.images" :key="i" :src="img" class="feed-image" fit="cover" />
        </div>
      </div>
      <el-empty v-if="!loading && !feeds.length" description="暂无好友动态" />
      <div v-if="hasMore" class="load-more">
        <el-button text type="primary" :loading="loadingMore" @click="loadMore">加载更多</el-button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import request from '@/api/request'
import { getUserInfo } from '@/utils/auth'

const publishText = ref('')
const publishing = ref(false)
const feeds = ref<any[]>([])
const loading = ref(false)
const loadingMore = ref(false)
const page = ref(1)
const pageSize = ref(10)
const hasMore = ref(true)
const myId = ref(getUserInfo()?.id || 0)

function formatTime(t: string) {
  if (!t) return ''
  const d = new Date(t)
  return `${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')} ${String(d.getHours()).padStart(2,'0')}:${String(d.getMinutes()).padStart(2,'0')}`
}

async function fetchFeeds(reset = false) {
  if (reset) { page.value = 1; hasMore.value = true }
  loading.value = true
  try {
    const res = await request.get('/feed/list', { params: { page: page.value, page_size: pageSize.value } })
    if (reset) feeds.value = res.data.list
    else feeds.value.push(...res.data.list)
    hasMore.value = res.data.list.length >= pageSize.value
  } catch { /* ignore */ } finally { loading.value = false }
}

async function loadMore() {
  page.value++
  loadingMore.value = true
  await fetchFeeds()
  loadingMore.value = false
}

async function handlePublish() {
  const content = publishText.value.trim()
  if (!content) { ElMessage.warning('请输入内容'); return }
  publishing.value = true
  try {
    await request.post('/feed/publish', { content })
    ElMessage.success('发布成功')
    publishText.value = ''
    fetchFeeds(true)
  } catch { ElMessage.error('发布失败') } finally { publishing.value = false }
}

async function handleDelete(id: number) {
  try {
    await request.delete(`/feed/${id}`)
    ElMessage.success('已删除')
    feeds.value = feeds.value.filter(f => f.id !== id)
  } catch { ElMessage.error('删除失败') }
}

onMounted(() => fetchFeeds(true))
</script>

<style scoped>
.feed-page { max-width: 680px; margin: 0 auto; }
.page-header { margin-bottom: 20px; }
.page-title { font-size: 22px; font-weight: 700; color: var(--text-primary); margin: 0; }
.publish-card { background: var(--bg-card); border-radius: var(--radius); border: 1px solid var(--border-color); padding: 16px; margin-bottom: 20px; }
.publish-card :deep(.el-textarea__inner) { background: rgba(255,255,255,0.05); border: 1px solid var(--border-color); color: var(--text-primary); border-radius: 8px; }
.publish-actions { display: flex; justify-content: space-between; align-items: center; margin-top: 12px; }
.publish-hint { font-size: 12px; color: var(--text-muted); }
.feed-list { display: flex; flex-direction: column; gap: 16px; }
.feed-card { background: var(--bg-card); border-radius: var(--radius); border: 1px solid var(--border-color); padding: 16px; }
.feed-header { display: flex; align-items: center; gap: 12px; margin-bottom: 12px; }
.feed-avatar { width: 40px; height: 40px; border-radius: 50%; background: linear-gradient(135deg, #1E40AF, #D97706); color: #fff; display: flex; align-items: center; justify-content: center; font-size: 16px; font-weight: 600; flex-shrink: 0; }
.feed-user { flex: 1; }
.feed-name { font-size: 14px; font-weight: 600; color: var(--text-primary); }
.feed-time { font-size: 12px; color: var(--text-muted); margin-top: 2px; }
.feed-content { font-size: 15px; color: var(--text-primary); line-height: 1.6; white-space: pre-wrap; word-break: break-word; }
.feed-images { display: flex; gap: 8px; margin-top: 12px; flex-wrap: wrap; }
.feed-image { width: 120px; height: 120px; border-radius: 8px; object-fit: cover; }
.load-more { text-align: center; padding: 16px; }
</style>
