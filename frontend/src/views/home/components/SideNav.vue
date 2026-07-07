<template>
  <aside class="side-nav">
    <div class="side-trigger">
      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 12h18M3 6h18M3 18h18"/></svg>
    </div>
    <div class="side-body">
      <div class="side-header">
        <span class="side-title">智能功能模块</span>
      </div>
      <div class="side-list">
        <div
          v-for="item in modules"
          :key="item.name"
          class="side-item"
          @click="navigate(item)"
        >
          <span class="side-icon">{{ item.icon }}</span>
          <span class="side-label">{{ item.name }}</span>
          <svg class="side-arrow" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="m9 18 6-6-6-6"/></svg>
        </div>
      </div>
    </div>
  </aside>
</template>

<script setup lang="ts">
import { useRouter } from 'vue-router'
import { getToken } from '@/utils/auth'

const router = useRouter()

const modules = [
  { name: '智能客服Agent', icon: '💬', route: '/admin/chat/sessions' },
  { name: '客户智能研判', icon: '🎯', route: '/admin/crm/leads' },
  { name: '企业智能助手', icon: '🏢', route: '/admin/employee/daily' },
  { name: '学生智能助手', icon: '🎓', route: '/admin/student/list' },
  { name: '智能报告中心', icon: '📊', route: '/admin/reports/list' },
  { name: '留学政策库', icon: '📚', route: '/admin/chat/knowledge' },
  { name: '课程项目中心', icon: '📖', route: '/admin/chat/sessions' },
  { name: '活动讲座', icon: '🎪', route: '/admin/chat/sessions' },
]

function navigate(item: { name: string; route: string }) {
  if (getToken()) {
    router.push(item.route)
  } else {
    router.push('/login')
  }
}
</script>

<style scoped>
.side-nav {
  position: fixed;
  top: 80px;
  left: 0;
  z-index: 100;
  display: flex;
  align-items: flex-start;
  animation: slide-in-left 0.6s ease-out 0.3s both;
  cursor: default;
}

.side-trigger {
  width: 28px;
  height: 60px;
  background: rgba(30, 58, 138, 0.4);
  backdrop-filter: blur(8px);
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-left: none;
  border-radius: 0 8px 8px 0;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #94A3B8;
  flex-shrink: 0;
  transition: all 0.3s;
  cursor: pointer;
}

.side-nav:hover .side-trigger {
  background: rgba(30, 58, 138, 0.6);
  color: #3B82F6;
}

.side-body {
  width: 220px;
  background: rgba(30, 58, 138, 0.55);
  backdrop-filter: blur(16px);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 0 12px 12px 0;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
  padding: 20px 16px;
  margin-left: -1px;
  transform: translateX(-100%);
  transition: transform 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  opacity: 0;
  pointer-events: none;
}

.side-nav:hover .side-body {
  transform: translateX(0);
  opacity: 1;
  pointer-events: auto;
}

.side-header {
  margin-bottom: 16px;
  padding-left: 8px;
  border-left: 3px solid;
  border-image: linear-gradient(180deg, #3B82F6, #D97706) 1;
}

.side-title {
  font-size: 14px;
  font-weight: 600;
  color: #fff;
}

.side-list {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.side-item {
  display: flex;
  align-items: center;
  height: 44px;
  padding: 0 12px;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s;
  color: #CBD5E1;
  font-size: 14px;
  gap: 10px;
}

.side-item:hover {
  background: rgba(255, 255, 255, 0.06);
  color: #fff;
}

.side-icon {
  font-size: 16px;
  width: 20px;
  text-align: center;
  flex-shrink: 0;
}

.side-label {
  flex: 1;
  white-space: nowrap;
}

.side-arrow {
  flex-shrink: 0;
  color: #64748B;
  opacity: 0;
  transition: opacity 0.3s;
}

.side-item:hover .side-arrow {
  opacity: 1;
}
</style>
