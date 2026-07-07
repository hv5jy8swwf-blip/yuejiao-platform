import axios from 'axios'
import { ElMessage } from 'element-plus'
import { getToken, removeToken, isGuest, removeGuest, getGuestToken } from '@/utils/auth'

const request = axios.create({
  baseURL: '/api/v1',
  timeout: 120000,
})

request.interceptors.request.use(
  (config) => {
    const token = getToken()
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    } else if (isGuest()) {
      const guestToken = getGuestToken()
      if (guestToken) {
        config.headers['X-Guest-Token'] = guestToken
      }
    }
    return config
  },
  (error) => Promise.reject(error)
)

request.interceptors.response.use(
  (response) => {
    const res = response.data
    if (res.code !== 200) {
      ElMessage.error(res.message || '请求失败')
      return Promise.reject(new Error(res.message))
    }
    return res
  },
  (error) => {
    const status = error.response?.status
    const method = error.config?.method?.toUpperCase()

    if (status === 401) {
      if (isGuest()) {
        ElMessage.warning('服务暂时不可用，请稍后重试')
      } else {
        removeToken()
        window.location.href = '/login'
      }
    } else if (status === 403) {
      const msg = error.response?.data?.detail || error.response?.data?.message || '无权限访问此资源'
      ElMessage.error(msg)
    } else if (status === 404 && method === 'GET') {
      // GET 请求 404：静默降级，不弹错误提示，让组件自行处理 fallback
      console.warn(`[API 404 静默] ${method} ${error.config?.url} → 降级为空数据`)
      return Promise.resolve({ data: null, code: 404, message: '接口暂未上线' })
    } else {
      ElMessage.error(error.response?.data?.message || error.message || '网络错误')
    }
    return Promise.reject(error)
  }
)

export default request
