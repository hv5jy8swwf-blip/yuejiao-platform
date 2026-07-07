<template>
  <el-container class="layout-container">
    <div v-if="mobileSidebarVisible" class="sidebar-overlay" @click="mobileSidebarVisible = false" />
    <el-aside
      :class="['layout-aside', { 'mobile-visible': mobileSidebarVisible }]"
      :width="isCollapse && !isMobile ? '68px' : '240px'"
    >
      <div class="sidebar-header">
        <div class="logo-wrapper" :class="{ collapsed: isCollapse && !isMobile }">
          <div class="logo-icon">
            <svg viewBox="0 0 48 48" width="32" height="32">
              <defs>
                <linearGradient id="logo-lg" x1="0%" y1="0%" x2="100%" y2="100%">
                  <stop offset="0%" stop-color="#1E40AF" />
                  <stop offset="100%" stop-color="#D97706" />
                </linearGradient>
              </defs>
              <rect x="4" y="4" width="40" height="40" rx="10" fill="url(#logo-lg)" />
              <text x="24" y="30" text-anchor="middle" fill="white" font-size="20" font-weight="bold">粤</text>
            </svg>
          </div>
          <span v-show="!isCollapse || isMobile" class="logo-text">粤教智能平台</span>
        </div>
      </div>

      <!-- 菜单搜索框（折叠时隐藏） -->
      <div v-show="!isCollapse || isMobile" class="sidebar-search">
        <el-input
          v-model="menuSearch"
          placeholder="搜索菜单..."
          size="small"
          clearable
          :prefix-icon="Search"
          class="sidebar-search-input"
        />
      </div>

      <el-scrollbar class="sidebar-scroll">
        <el-menu
          :default-active="route.path"
          :collapse="isCollapse && !isMobile"
          :router="true"
          :unique-opened="false"
          class="sidebar-menu"
          @select="onMenuSelect"
        >
          <template v-if="userStore.isGuestMode">
            <el-menu-item index="/admin/chat/sessions">
              <el-icon><ChatDotSquare /></el-icon>
              <template #title>客服对话</template>
            </el-menu-item>
            <div class="sidebar-guest-footer" v-show="!isCollapse || isMobile">
              <div class="guest-brand">粤教智能平台</div>
              <div class="guest-register-link" @click="handleGuestLogin">
                <el-icon><User /></el-icon>
                <span>注册享受更多功能</span>
              </div>
            </div>
          </template>
          <SidebarMenuItem v-else v-for="menu in filteredMenus" :key="menu.id" :item="menu" />
        </el-menu>
      </el-scrollbar>

      <div class="sidebar-footer" v-show="!isMobile">
        <div class="collapse-trigger" @click="isCollapse = !isCollapse">
          <el-icon :class="{ rotated: isCollapse }"><Fold /></el-icon>
        </div>
      </div>
    </el-aside>

    <el-container>
      <el-header class="layout-header">
        <div class="header-left">
          <el-button class="menu-toggle-btn" text @click="toggleMobileMenu">
            <el-icon size="20"><Operation /></el-icon>
          </el-button>
          <el-breadcrumb separator="/" class="app-breadcrumb">
            <el-breadcrumb-item :to="{ path: userStore.userType === 'STUDENT' ? '/admin/student/dashboard' : userStore.userType === 'ADMIN' ? '/admin/admin-dashboard' : userStore.userType === 'EMPLOYEE' ? '/admin/teacher-dashboard' : '/admin/dashboard' }">
              <el-icon><HomeFilled /></el-icon>
            </el-breadcrumb-item>
            <el-breadcrumb-item v-if="route.meta.title">
              {{ route.meta.title }}
            </el-breadcrumb-item>
          </el-breadcrumb>
        </div>
        <div class="header-right">
            <el-tooltip :content="isDarkTheme ? '切换亮色模式' : '切换暗色模式'" placement="bottom">
              <span class="theme-toggle-btn" @click="toggleTheme">
                <el-icon :size="18"><component :is="isDarkTheme ? Sunny : Moon" /></el-icon>
              </span>
            </el-tooltip>
            <el-dropdown trigger="click">
              <span class="user-info">
                <div class="user-avatar">
                  <span>{{ userStore.displayName[0] }}</span>
                </div>
                <span class="username" v-show="!isMobile">{{ userStore.displayName }}</span>
                <el-icon class="dropdown-icon"><ArrowDown /></el-icon>
              </span>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item v-if="!userStore.isGuestMode" @click="handleProfile">
                    <el-icon><User /></el-icon>个人中心
                  </el-dropdown-item>
                  <el-dropdown-item v-if="userStore.isGuestMode" @click="handleGuestLogin">
                    <el-icon><SwitchButton /></el-icon>登录 / 注册
                  </el-dropdown-item>
                  <el-dropdown-item v-else divided @click="handleLogout">
                    <el-icon><SwitchButton /></el-icon>退出登录
                  </el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
        </div>
      </el-header>

      <el-main class="layout-main">
        <router-view v-slot="{ Component }">
          <transition name="fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessageBox } from 'element-plus'
import { HomeFilled, ArrowDown, User, SwitchButton, Odometer, ChatDotSquare, Operation, Search, Moon, Sunny } from '@element-plus/icons-vue'
import { useUserStore } from '@/store'
import SidebarMenuItem from './SidebarMenuItem.vue'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()
const isCollapse = ref(false)
const mobileSidebarVisible = ref(false)
const isMobile = ref(false)
const menuSearch = ref('')
const isDarkTheme = ref(localStorage.getItem('theme') === 'dark')

const filteredMenus = computed(() => {
  const keyword = menuSearch.value.trim().toLowerCase()
  if (!keyword) return userStore.currentMenus

  function matchMenu(menu: any): boolean {
    if (menu.menu_name?.toLowerCase().includes(keyword)) return true
    if (menu.children?.some((child: any) => matchMenu(child))) return true
    return false
  }

  function filterMenu(menu: any): any {
    if (menu.menu_name?.toLowerCase().includes(keyword) && !menu.children?.length) {
      return menu
    }
    const filteredChildren = menu.children?.filter((child: any) => matchMenu(child)).map((child: any) => filterMenu(child)).filter(Boolean)
    if (filteredChildren?.length) {
      return { ...menu, children: filteredChildren }
    }
    if (menu.menu_name?.toLowerCase().includes(keyword)) {
      return { ...menu, children: [] }
    }
    return null
  }

  return userStore.currentMenus.filter(matchMenu).map(filterMenu).filter(Boolean)
})

function checkMobile() {
  isMobile.value = window.innerWidth < 768
  if (!isMobile.value) {
    mobileSidebarVisible.value = false
  }
}

onMounted(() => {
  checkMobile()
  window.addEventListener('resize', checkMobile)
  if (!userStore.isGuestMode) {
    userStore.fetchMenus()
  }
  // 初始化主题
  const savedTheme = localStorage.getItem('theme')
  if (savedTheme === 'dark') {
    isDarkTheme.value = true
    document.documentElement.setAttribute('data-theme', 'dark')
  }
})

onUnmounted(() => {
  window.removeEventListener('resize', checkMobile)
})

function toggleMobileMenu() {
  mobileSidebarVisible.value = !mobileSidebarVisible.value
}

function onMenuSelect() {
  if (isMobile.value) {
    mobileSidebarVisible.value = false
  }
}

function handleProfile() {
  router.push('/admin/profile')
}

function handleGuestLogin() {
  router.push('/login')
}

function handleLogout() {
  ElMessageBox.confirm('确定退出登录吗？', '提示').then(() => {
    userStore.logout()
    router.push('/login')
  }).catch(() => {})
}

function toggleTheme() {
  isDarkTheme.value = !isDarkTheme.value
  document.documentElement.setAttribute('data-theme', isDarkTheme.value ? 'dark' : 'light')
  localStorage.setItem('theme', isDarkTheme.value ? 'dark' : 'light')
}
</script>

<style scoped>
.layout-container {
  height: 100vh;
  background: var(--bg-page);
  animation: fade-in-up 0.4s ease-out;
}

.layout-aside {
  background: var(--bg-card);
  border-right: 1px solid var(--border-color);
  display: flex;
  flex-direction: column;
  transition: width 0.3s cubic-bezier(0.4, 0, 0.2, 1), transform 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  overflow: hidden;
  z-index: 100;
}

.sidebar-search {
  padding: 8px 16px 4px;
}

.sidebar-search-input :deep(.el-input__wrapper) {
  border-radius: 8px;
  background: var(--bg-card-hover);
  border: 1px solid var(--border-color);
  box-shadow: none !important;
}

.sidebar-search-input :deep(.el-input__wrapper:hover) {
  border-color: var(--primary);
}

.sidebar-search-input :deep(.el-input__wrapper.is-focus) {
  border-color: var(--primary);
  box-shadow: 0 0 0 3px rgba(30, 64, 175, 0.1) !important;
}

.sidebar-search-input :deep(.el-input__inner) {
  height: 32px;
  font-size: 13px;
  color: var(--text-secondary);
}

.sidebar-search-input :deep(.el-input__prefix) {
  color: var(--text-muted);
}

.theme-toggle-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  border-radius: 50%;
  cursor: pointer;
  transition: var(--transition);
  color: var(--text-secondary);
}

.theme-toggle-btn:hover {
  background: var(--primary-bg);
  color: var(--primary);
}

.sidebar-header {
  padding: 16px;
  border-bottom: 1px solid var(--border-color);
}

.logo-wrapper {
  display: flex;
  align-items: center;
  gap: 12px;
  transition: var(--transition);
}

.logo-wrapper.collapsed {
  justify-content: center;
}

.logo-icon {
  display: flex;
  align-items: center;
  flex-shrink: 0;
}

.logo-text {
  font-size: 18px;
  font-weight: 700;
  color: var(--text-primary);
  white-space: nowrap;
}

.sidebar-scroll {
  flex: 1;
  padding: 8px 0;
}

.sidebar-scroll :deep(.el-scrollbar__view) {
  height: 100%;
}

.sidebar-menu {
  border-right: none;
  background: transparent;
}

.sidebar-menu :deep(.el-menu-item),
.sidebar-menu :deep(.el-sub-menu__title) {
  color: var(--text-secondary);
  transition: var(--transition);
  margin: 2px 8px;
  border-radius: 8px;
  height: 44px;
  line-height: 44px;
}

.sidebar-menu :deep(.el-menu-item:hover),
.sidebar-menu :deep(.el-sub-menu__title:hover) {
  background: var(--primary-bg);
  color: var(--primary);
}

.sidebar-menu :deep(.el-menu-item.is-active) {
  background: var(--primary-bg);
  color: var(--primary);
  font-weight: 600;
  position: relative;
}
.sidebar-menu :deep(.el-menu-item.is-active)::before {
  content: '';
  position: absolute;
  left: 0;
  top: 6px;
  bottom: 6px;
  width: 3px;
  background: var(--primary);
  border-radius: 0 2px 2px 0;
}

.sidebar-menu :deep(.el-sub-menu .el-menu) {
  background: transparent;
}

.sidebar-menu :deep(.el-sub-menu .el-menu .el-menu-item) {
  padding-left: 52px !important;
  height: 40px;
  line-height: 40px;
}

.sidebar-menu :deep(.el-sub-menu .el-menu .el-menu-item.is-active) {
  background: var(--primary-bg);
  color: var(--primary);
  font-weight: 600;
  box-shadow: none;
  position: relative;
}
.sidebar-menu :deep(.el-sub-menu .el-menu .el-menu-item.is-active)::before {
  content: '';
  position: absolute;
  left: 0;
  top: 4px;
  bottom: 4px;
  width: 3px;
  background: var(--primary);
  border-radius: 0 2px 2px 0;
}

.sidebar-footer {
  padding: 12px 16px;
  border-top: 1px solid var(--border-color);
}

.collapse-trigger {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 36px;
  cursor: pointer;
  color: var(--text-muted);
  border-radius: 8px;
  transition: var(--transition);
}

.collapse-trigger:hover {
  background: var(--primary-bg);
  color: var(--primary);
}

.collapse-trigger .rotated {
  transform: rotate(180deg);
}

.sidebar-overlay {
  display: none;
}

.sidebar-guest-footer {
  padding: 16px;
  margin-top: auto;
  border-top: 1px solid var(--border-color);
}
.guest-brand {
  font-size: 12px;
  color: var(--text-muted);
  margin-bottom: 10px;
}
.guest-register-link {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
  border-radius: 8px;
  font-size: 13px;
  color: var(--primary);
  cursor: pointer;
  transition: var(--transition);
  background: var(--primary-bg);
}
.guest-register-link:hover {
  background: rgba(30, 64, 175, 0.12);
}

.layout-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 60px;
  padding: 0 16px;
  background: #fff;
  border-bottom: 1px solid var(--border-color);
  box-shadow: 0 1px 2px rgba(0,0,0,0.04);
}

.header-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

.menu-toggle-btn {
  display: none;
  color: var(--text-secondary);
}

.app-breadcrumb :deep(.el-breadcrumb__inner) {
  color: var(--text-secondary);
  font-size: 13px;
}

.app-breadcrumb :deep(.el-breadcrumb__inner.is-link) {
  color: var(--text-muted);
}

.app-breadcrumb :deep(.el-breadcrumb__inner.is-link:hover) {
  color: var(--primary);
}

.app-breadcrumb :deep(.el-breadcrumb__item:last-child .el-breadcrumb__inner) {
  color: var(--primary);
  font-weight: 500;
}

.app-breadcrumb :deep(.el-icon) {
  font-size: 16px;
  vertical-align: middle;
}

.header-right {
  display: flex;
  align-items: center;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 10px;
  cursor: pointer;
  padding: 4px 8px;
  border-radius: 8px;
  transition: var(--transition);
}

.user-info:hover {
  background: var(--primary-bg);
}

.user-avatar {
  width: 34px;
  height: 34px;
  border-radius: 50%;
  background: var(--primary-gradient);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 15px;
  font-weight: 700;
  color: #fff;
  flex-shrink: 0;
  box-shadow: 0 2px 8px var(--primary-glow);
  letter-spacing: 1px;
}

.username {
  font-size: 14px;
  color: var(--text-primary);
}

.dropdown-icon {
  font-size: 12px;
  color: var(--text-muted);
}

.layout-main {
  padding: 24px;
  overflow-y: auto;
  background: transparent;
}

@media (max-width: 768px) {
  .layout-aside {
    position: fixed;
    left: 0;
    top: 0;
    bottom: 0;
    width: 240px !important;
    transform: translateX(-100%);
    box-shadow: 4px 0 24px rgba(0,0,0,0.15);
  }

  .layout-aside.mobile-visible {
    transform: translateX(0);
  }

  .sidebar-overlay {
    display: block;
    position: fixed;
    inset: 0;
    background: rgba(0,0,0,0.4);
    z-index: 99;
  }

  .menu-toggle-btn {
    display: inline-flex !important;
  }

  .layout-main {
    padding: 16px;
  }

  .layout-header {
    padding: 0 12px;
  }
}
</style>
