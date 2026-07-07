<template>
  <header class="nav-header">
    <div class="nav-inner">
      <div class="nav-left">
        <div class="logo" @click="scrollTo('top')">
          <svg viewBox="0 0 48 48" width="36" height="36">
            <defs>
              <linearGradient id="nav-logo" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" stop-color="#3B82F6" />
                <stop offset="100%" stop-color="#D97706" />
              </linearGradient>
            </defs>
            <polygon points="24,3 44,14 44,34 24,45 4,34 4,14" fill="url(#nav-logo)" />
            <text x="24" y="30" text-anchor="middle" fill="white" font-size="18" font-weight="bold">粤</text>
          </svg>
          <div class="logo-text">
            <span class="logo-title">粤教智能服务平台</span>
            <span class="logo-sub">GUANGDONG EDUCATION AI</span>
          </div>
        </div>
      </div>
      <nav class="nav-menu">
        <a
          v-for="item in menuItems"
          :key="item.id"
          :class="['nav-link', { active: activeSection === item.id }]"
          @click="scrollTo(item.id)"
        >{{ item.label }}</a>
      </nav>
      <div class="nav-right">
        <button class="icon-btn" title="搜索">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.35-4.35"/></svg>
        </button>
        <button class="icon-btn" title="消息通知">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"/><path d="M13.73 21a2 2 0 0 1-3.46 0"/></svg>
          <span class="badge"></span>
        </button>
        <button class="login-btn" @click="goLogin">登录 / 注册</button>
      </div>
    </div>
  </header>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const activeSection = ref('top')

const menuItems = [
  { id: 'top', label: '首页' },
  { id: 'service', label: '智能客服' },
  { id: 'courses', label: '课程项目' },
  { id: 'policy', label: '留学政策' },
  { id: 'about', label: '关于我们' },
]

function scrollTo(sectionId: string) {
  if (sectionId === 'top') {
    window.scrollTo({ top: 0, behavior: 'smooth' })
    return
  }
  const el = document.getElementById(sectionId)
  if (el) {
    const offset = 80
    const top = el.getBoundingClientRect().top + window.scrollY - offset
    window.scrollTo({ top, behavior: 'smooth' })
  }
}

function onScroll() {
  const sections = menuItems.map(m => m.id).filter(id => id !== 'top')
  let current = 'top'
  for (const id of sections) {
    const el = document.getElementById(id)
    if (el) {
      const rect = el.getBoundingClientRect()
      if (rect.top <= 120) {
        current = id
      }
    }
  }
  activeSection.value = current
}

function goLogin() {
  router.push('/login')
}

onMounted(() => {
  window.addEventListener('scroll', onScroll, { passive: true })
})
onUnmounted(() => {
  window.removeEventListener('scroll', onScroll)
})
</script>

<style scoped>
.nav-header {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  height: 64px;
  z-index: 1000;
  background: rgba(10, 22, 40, 0.8);
  backdrop-filter: blur(20px);
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
}

.nav-inner {
  max-width: 1400px;
  margin: 0 auto;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 40px;
}

.nav-left {
  display: flex;
  align-items: center;
}

.logo {
  display: flex;
  align-items: center;
  gap: 12px;
  cursor: pointer;
}

.logo-text {
  display: flex;
  flex-direction: column;
}

.logo-title {
  font-size: 18px;
  font-weight: 700;
  color: #fff;
  line-height: 1.3;
}

.logo-sub {
  font-size: 10px;
  color: #94A3B8;
  letter-spacing: 2px;
  line-height: 1.3;
}

.nav-menu {
  display: flex;
  align-items: center;
  gap: 32px;
}

.nav-link {
  font-size: 14px;
  color: rgba(255, 255, 255, 0.9);
  text-decoration: none;
  position: relative;
  padding-bottom: 2px;
  cursor: pointer;
  transition: color 0.3s;
}

.nav-link::after {
  content: '';
  position: absolute;
  bottom: -2px;
  left: 0;
  width: 0;
  height: 2px;
  background: linear-gradient(90deg, #3B82F6, #D97706);
  transition: width 0.3s;
  border-radius: 1px;
}

.nav-link:hover {
  color: #fff;
}

.nav-link:hover::after,
.nav-link.active::after {
  width: 100%;
}

.nav-link.active {
  color: #fff;
}

.nav-right {
  display: flex;
  align-items: center;
  gap: 12px;
}

.icon-btn {
  position: relative;
  background: transparent;
  border: none;
  color: #94A3B8;
  width: 36px;
  height: 36px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.3s;
}

.icon-btn:hover {
  color: #fff;
  background: rgba(255, 255, 255, 0.06);
}

.badge {
  position: absolute;
  top: 8px;
  right: 8px;
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #ef4444;
}

.login-btn {
  padding: 8px 20px;
  background: linear-gradient(135deg, #F59E0B 0%, #D97706 100%);
  border: none;
  border-radius: 20px;
  color: #fff;
  font-size: 14px;
  cursor: pointer;
  transition: all 0.3s;
  white-space: nowrap;
}

.login-btn:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 16px rgba(217, 119, 6, 0.5);
}
</style>
