import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { login as loginApi, getUserInfo as getUserInfoApi } from '@/api/auth'
import { getAvailableAgents } from '@/api/agent'
import request from '@/api/request'
import { getToken, setToken, setRefreshToken, setUserInfo, removeToken, getUserInfo as getStoredUser, isGuest as getGuest, setGuest, removeGuest } from '@/utils/auth'

export const useUserStore = defineStore('user', () => {
  const token = ref(getToken())
  const userInfo = ref(getStoredUser())
  const guestMode = ref(getGuest())
  const availableAgents = ref<any[]>([])
  const currentAgentId = ref('customer_service')
  const currentMenus = ref<any[]>([])

  const isLoggedIn = computed(() => !!token.value)
  const isGuestMode = computed(() => guestMode.value && !token.value)
  const displayName = computed(() => {
    if (userInfo.value?.real_name) return userInfo.value.real_name
    if (isGuestMode.value) return '游客'
    return '用户'
  })
  const roles = computed(() => userInfo.value?.roles || [])
  const permissions = computed(() => userInfo.value?.permissions || [])
  const userType = computed(() => userInfo.value?.user_type || (isGuestMode.value ? 'GUEST' : ''))
  const currentAgent = computed(() => {
    const found = availableAgents.value.find((a: any) => a.agent_id === currentAgentId.value)
    if (found) return found
    return { agent_id: currentAgentId.value, name: currentAgentId.value, icon: '粤', welcome_message: '你好！我是粤教智能助手，可以回答留学、课程相关的问题。请问有什么可以帮助你的？', gradient: '#06B6D4,#8B5CF6' }
  })

  async function login(credentials: { username: string; password: string }) {
    const res = await loginApi(credentials)
    const data = res.data
    token.value = data.access_token
    setToken(data.access_token)
    setRefreshToken(data.refresh_token)
    userInfo.value = data.user_info
    setUserInfo(data.user_info)
    removeGuest()
    return data
  }

  async function fetchUserInfo() {
    const res = await getUserInfoApi()
    userInfo.value = res.data
    setUserInfo(res.data)
  }

  async function fetchAgents() {
    try {
      const res = await getAvailableAgents()
      availableAgents.value = res.data.agents || []
      if (res.data.current_agent) {
        currentAgentId.value = res.data.current_agent
      }
    } catch {
      availableAgents.value = []
    }
  }

  async function fetchMenus() {
    try {
      const res = await request.get('/system/menus/current')
      currentMenus.value = res.data || []
    } catch {
      currentMenus.value = []
    }
  }

  function setCurrentAgent(agentId: string) {
    currentAgentId.value = agentId
  }

  function enterGuestMode() {
    guestMode.value = true
    setGuest()
  }

  function logout() {
    token.value = null
    userInfo.value = null
    guestMode.value = false
    availableAgents.value = []
    currentAgentId.value = 'customer_service'
    removeToken()
  }

  return {
    token, userInfo, guestMode, availableAgents, currentAgentId, currentMenus,
    isLoggedIn, isGuestMode, displayName, roles, permissions, userType,
    currentAgent,
    login, fetchUserInfo, fetchAgents, fetchMenus, setCurrentAgent,
    enterGuestMode, logout,
  }
})
