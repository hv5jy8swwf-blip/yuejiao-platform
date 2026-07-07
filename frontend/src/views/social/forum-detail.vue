<template>
  <div class="forum-detail" v-loading="loading">
    <div class="back-bar">
      <el-button text @click="router.back()"><el-icon><ArrowLeft /></el-icon>返回论坛</el-button>
    </div>

    <div v-if="post" class="detail-card">
      <div class="post-header">
        <span class="post-category">{{ post.category }}</span>
        <span v-if="post.is_top" class="badge top">置顶</span>
        <span v-if="post.is_essence" class="badge essence">精华</span>
      </div>
      <h1 class="post-title">{{ post.title }}</h1>
      <div class="post-meta">
        <span>{{ post.user.real_name }}</span>
        <span>{{ post.create_time?.slice(0, 10) }}</span>
        <span><el-icon><View /></el-icon>{{ post.view_count }}</span>
        <span><el-icon><ChatDotSquare /></el-icon>{{ post.comment_count }}</span>
        <span><el-icon><StarFilled /></el-icon>{{ post.like_count }}</span>
      </div>
      <div class="post-content">{{ post.content }}</div>
      <div class="post-actions">
        <el-button :type="post.is_liked ? 'warning' : 'default'" @click="toggleLike">
          <el-icon><StarFilled /></el-icon>{{ post.is_liked ? '已赞' : '点赞' }} ({{ post.like_count }})
        </el-button>
        <el-button v-if="post.user.id === currentUserId" @click="handleDelete">删除</el-button>
      </div>
    </div>

    <div class="comments-section">
      <h3>评论 ({{ post?.comment_count || 0 }})</h3>
      <div class="comment-input">
        <el-input v-model="commentContent" type="textarea" :rows="3" placeholder="写下你的评论..." />
        <el-button type="primary" style="margin-top:8px" @click="submitComment">发表评论</el-button>
      </div>
      <div v-for="c in comments" :key="c.id" class="comment-item">
        <div class="comment-header">
          <strong>{{ c.user.real_name }}</strong>
          <span class="comment-time">{{ c.create_time?.slice(0, 16) }}</span>
          <el-button v-if="c.user.id === currentUserId" text size="small" type="danger" @click="deleteComment(c.id)">删除</el-button>
        </div>
        <div class="comment-content">{{ c.content }}</div>
      </div>
      <el-empty v-if="comments.length === 0" description="暂无评论" />
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { ArrowLeft, View, ChatDotSquare, StarFilled } from '@element-plus/icons-vue'
import request from '@/api/request'

const route = useRoute()
const router = useRouter()
const loading = ref(false)
const post = ref<any>(null)
const comments = ref<any[]>([])
const commentContent = ref('')
const currentUserId = ref(0)

async function fetchDetail() {
  loading.value = true
  try {
    const res = await request.get(`/forum/posts/${route.params.id}`)
    post.value = res.data
    comments.value = res.data.comments || []
  } catch { ElMessage.error('帖子不存在'); router.push('/admin/social/forum') } finally { loading.value = false }
}

async function toggleLike() {
  try {
    const res = await request.post(`/forum/posts/${post.value.id}/like`)
    post.value.is_liked = res.data.data.liked
    post.value.like_count = res.data.data.like_count
  } catch { /* ignore */ }
}

async function submitComment() {
  if (!commentContent.value.trim()) return
  try {
    await request.post(`/forum/posts/${post.value.id}/comments`, { content: commentContent.value })
    ElMessage.success('评论成功')
    commentContent.value = ''
    fetchDetail()
  } catch { /* ignore */ }
}

async function handleDelete() {
  try {
    await ElMessageBox.confirm('确定删除此帖子？')
    await request.delete(`/forum/posts/${post.value.id}`)
    ElMessage.success('删除成功')
    router.push('/admin/social/forum')
  } catch { /* ignore */ }
}

async function deleteComment(commentId: number) {
  try {
    await ElMessageBox.confirm('确定删除此评论？')
    await request.delete(`/forum/comments/${commentId}`)
    ElMessage.success('删除成功')
    fetchDetail()
  } catch { /* ignore */ }
}

onMounted(fetchDetail)
</script>

<style scoped>
.forum-detail { padding: 24px; max-width: 800px; margin: 0 auto; }
.back-bar { margin-bottom: 16px; }
.detail-card { background: #fff; border-radius: 12px; padding: 24px; margin-bottom: 20px; }
.post-header { display: flex; gap: 8px; margin-bottom: 12px; }
.post-category { font-size: 12px; background: var(--primary-bg); color: var(--primary); padding: 2px 8px; border-radius: 4px; }
.badge { font-size: 12px; padding: 2px 8px; border-radius: 4px; }
.badge.top { background: var(--warning-bg); color: var(--text-warning); }
.badge.essence { background: var(--danger-bg); color: var(--text-danger); }
.post-title { font-size: 22px; font-weight: 600; margin: 0 0 12px; }
.post-meta { display: flex; gap: 16px; font-size: 13px; color: var(--text-secondary); margin-bottom: 20px; }
.post-content { font-size: 15px; line-height: 1.8; color: var(--text-primary); margin-bottom: 20px; white-space: pre-wrap; }
.post-actions { display: flex; gap: 12px; }
.comments-section { background: #fff; border-radius: 12px; padding: 24px; }
.comments-section h3 { margin: 0 0 16px; }
.comment-input { margin-bottom: 20px; }
.comment-item { padding: 12px 0; border-bottom: 1px solid var(--border-color); }
.comment-item:last-child { border-bottom: none; }
.comment-header { display: flex; align-items: center; gap: 12px; margin-bottom: 6px; }
.comment-time { font-size: 12px; color: var(--text-muted); }
.comment-content { font-size: 14px; line-height: 1.6; }
</style>
