<template>
  <div class="forum-page">
    <div class="page-header">
      <h1 class="page-title">论坛</h1>
      <el-button type="primary" @click="showPostDialog = true">发布帖子</el-button>
    </div>

    <el-tabs v-model="activeCategory" @tab-change="fetchPosts" style="margin-bottom: 16px;">
      <el-tab-pane label="全部" name="" />
      <el-tab-pane v-for="cat in categories" :key="cat.category" :label="cat.category" :name="cat.category" />
    </el-tabs>

    <div class="sort-bar">
      <el-radio-group v-model="sort" size="small" @change="fetchPosts">
        <el-radio-button value="latest">最新</el-radio-button>
        <el-radio-button value="hot">热门</el-radio-button>
      </el-radio-group>
    </div>

    <div v-loading="loading" class="post-list">
      <div v-for="post in posts" :key="post.id" class="post-card" @click="goDetail(post.id)">
        <div class="post-header">
          <span class="post-category">{{ post.category }}</span>
          <span v-if="post.is_top" class="post-badge top">置顶</span>
          <span v-if="post.is_essence" class="post-badge essence">精华</span>
        </div>
        <h3 class="post-title">{{ post.title }}</h3>
        <p class="post-excerpt">{{ post.content }}</p>
        <div class="post-meta">
          <span class="post-author">{{ post.user.real_name }}</span>
          <span>{{ post.create_time?.slice(0, 10) }}</span>
          <span><el-icon><View /></el-icon>{{ post.view_count }}</span>
          <span><el-icon><ChatDotSquare /></el-icon>{{ post.comment_count }}</span>
          <span :class="{ liked: post.is_liked }"><el-icon><StarFilled /></el-icon>{{ post.like_count }}</span>
        </div>
      </div>
      <el-empty v-if="!loading && posts.length === 0" description="暂无帖子" />
    </div>

    <div class="pagination-wrap" v-if="total > pageSize">
      <el-pagination background layout="prev,pager,next" :total="total" :page-size="pageSize" v-model:current-page="page" @current-change="fetchPosts" />
    </div>

    <el-dialog v-model="showPostDialog" title="发布帖子" width="600px" :close-on-click-modal="false">
      <el-form :model="postForm" label-width="80px">
        <el-form-item label="分类">
          <el-select v-model="postForm.category">
            <el-option v-for="c in allCategoryNames" :key="c" :label="c" :value="c" />
          </el-select>
        </el-form-item>
        <el-form-item label="标题">
          <el-input v-model="postForm.title" placeholder="请输入标题" maxlength="200" show-word-limit />
        </el-form-item>
        <el-form-item label="内容">
          <el-input v-model="postForm.content" type="textarea" :rows="6" placeholder="请输入内容" />
        </el-form-item>
        <el-form-item label="标签">
          <el-input v-model="postForm.tags" placeholder="逗号分隔，如: 留学,雅思" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showPostDialog = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handlePost">发布</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { View, ChatDotSquare, StarFilled } from '@element-plus/icons-vue'
import request from '@/api/request'

const router = useRouter()
const loading = ref(false)
const posts = ref<any[]>([])
const total = ref(0)
const page = ref(1)
const pageSize = 20
const activeCategory = ref('')
const sort = ref('latest')
const categories = ref<any[]>([])
const allCategoryNames = ['留学交流', '学习分享', '生活日常', '求助答疑', '闲聊']
const showPostDialog = ref(false)
const submitting = ref(false)
const postForm = ref({ title: '', content: '', category: '闲聊', tags: '' })

async function fetchCategories() {
  try {
    const res = await request.get('/forum/categories')
    categories.value = res.data.data
  } catch { /* ignore */ }
}

async function fetchPosts() {
  loading.value = true
  try {
    const res = await request.get('/forum/posts', { params: { page: page.value, page_size: pageSize, category: activeCategory.value || undefined, sort: sort.value } })
    posts.value = res.data.list
    total.value = res.data.total
  } catch { /* ignore */ } finally { loading.value = false }
}

async function handlePost() {
  if (!postForm.value.title.trim() || !postForm.value.content.trim()) {
    ElMessage.warning('请填写标题和内容')
    return
  }
  submitting.value = true
  try {
    await request.post('/forum/posts', postForm.value)
    ElMessage.success('发布成功')
    showPostDialog.value = false
    postForm.value = { title: '', content: '', category: '闲聊', tags: '' }
    fetchPosts()
  } catch { /* ignore */ } finally { submitting.value = false }
}

function goDetail(id: number) {
  router.push(`/admin/social/forum/${id}`)
}

onMounted(() => { fetchCategories(); fetchPosts() })
</script>

<style scoped>
.forum-page { padding: 24px; }
.sort-bar { margin-bottom: 16px; display: flex; gap: 12px; }
.post-list { display: flex; flex-direction: column; gap: 12px; }
.post-card { background: var(--bg-card); border-radius: 10px; padding: 16px; cursor: pointer; transition: box-shadow .2s; border: 1px solid var(--border-color); }
.post-card:hover { box-shadow: 0 2px 12px rgba(0,0,0,.08); }
.post-header { display: flex; gap: 8px; margin-bottom: 8px; }
.post-category { font-size: 12px; background: var(--primary-bg); color: var(--primary); padding: 2px 8px; border-radius: 4px; }
.post-badge { font-size: 12px; padding: 2px 8px; border-radius: 4px; }
.post-badge.top { background: var(--warning-bg); color: var(--text-warning); }
.post-badge.essence { background: var(--danger-bg); color: var(--text-danger); }
.post-title { font-size: 16px; font-weight: 600; margin: 0 0 6px; color: var(--text-primary); }
.post-excerpt { font-size: 14px; color: var(--text-secondary); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; margin: 0 0 10px; }
.post-meta { display: flex; gap: 16px; font-size: 13px; color: var(--text-muted); }
.post-meta .liked { color: var(--text-danger); }
.pagination-wrap { margin-top: 20px; display: flex; justify-content: center; }
</style>
