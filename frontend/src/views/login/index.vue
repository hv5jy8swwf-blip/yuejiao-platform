<template>
  <div class="login-container">
    <canvas ref="canvasRef" class="bg-canvas"></canvas>
    <div class="bg-gradient-overlay"></div>
    <div class="corner-halo corner-halo--tl"></div>
    <div class="corner-halo corner-halo--br"></div>
    <div class="grid-overlay"></div>
    <div class="login-card">
      <div class="card-glow"></div>
      <div class="card-content">
        <div class="logo-area">
          <div class="logo-icon">
            <svg viewBox="0 0 52 52" width="52" height="52">
              <defs>
                <linearGradient id="login-logo-grad" x1="0%" y1="0%" x2="100%" y2="100%">
                  <stop offset="0%" stop-color="#1E40AF" />
                  <stop offset="100%" stop-color="#D97706" />
                </linearGradient>
              </defs>
              <polygon points="26,2 48,14 48,38 26,50 4,38 4,14" fill="url(#login-logo-grad)" />
              <text x="26" y="32" text-anchor="middle" fill="white" font-size="22" font-weight="bold">粤</text>
            </svg>
          </div>
          <h1 class="title">粤教智能服务平台</h1>
          <div class="subtitle-row">
            <span class="subtitle-line"></span>
            <span class="subtitle-text">AI 赋能 · 智慧教育</span>
            <span class="subtitle-line"></span>
          </div>
        </div>
        <el-form ref="formRef" :model="form" :rules="rules" size="large" class="login-form">
          <el-form-item prop="username">
            <el-input v-model="form.username" placeholder="用户名" :prefix-icon="UserIcon" />
          </el-form-item>
          <el-form-item prop="password">
            <el-input v-model="form.password" type="password" placeholder="密码" :prefix-icon="LockIcon" show-password />
          </el-form-item>
          <el-form-item>
            <el-button :loading="loading" class="login-btn" @click="handleLogin">
              <span v-if="!loading">登 录</span>
              <span v-else>验证中...</span>
            </el-button>
          </el-form-item>
        </el-form>
        <div class="action-links">
          <span class="link-text" @click="goRegister">没有账号？立即注册</span>
          <span class="guest-link" @click="enterGuest">游客模式</span>
        </div>
        <div class="footer-info">
          <span>广东省教育服务有限公司</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, onUnmounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { User, Lock } from '@element-plus/icons-vue'
import { useUserStore } from '@/store'

const UserIcon = User
const LockIcon = Lock

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()
const formRef = ref()
const loading = ref(false)
const canvasRef = ref<HTMLCanvasElement>()

const form = reactive({
  username: 'admin',
  password: 'admin123',
})

const rules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }],
}

let animationId = 0

function initParticles() {
  const canvas = canvasRef.value!
  const ctx = canvas.getContext('2d')!
  let w = canvas.width = window.innerWidth
  let h = canvas.height = window.innerHeight
  const colors = ['rgba(30, 64, 175, ', 'rgba(217, 119, 6, ', 'rgba(255, 255, 255, ']
  const particles: { x: number; y: number; vx: number; vy: number; size: number; alpha: number; color: string }[] = []
  const count = Math.min(80, Math.floor((w * h) / 15000))

  for (let i = 0; i < count; i++) {
    particles.push({
      x: Math.random() * w,
      y: Math.random() * h,
      vx: (Math.random() - 0.5) * 0.4,
      vy: (Math.random() - 0.5) * 0.4,
      size: Math.random() * 4 + 2,
      alpha: Math.random() * 0.4 + 0.15,
      color: colors[Math.floor(Math.random() * colors.length)],
    })
  }

  let lastTime = 0
  const fps = 30
  const interval = 1000 / fps

  function draw(time: number) {
    const delta = time - lastTime
    if (delta < interval) {
      animationId = requestAnimationFrame(draw)
      return
    }
    lastTime = time - (delta % interval)

    ctx.clearRect(0, 0, w, h)
    for (let i = 0; i < particles.length; i++) {
      const p = particles[i]
      p.x += p.vx
      p.y += p.vy
      if (p.x < 0 || p.x > w) p.vx *= -1
      if (p.y < 0 || p.y > h) p.vy *= -1
      ctx.beginPath()
      ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2)
      ctx.fillStyle = `${p.color}${p.alpha})`
      ctx.fill()
      for (let j = i + 1; j < particles.length; j++) {
        const dx = p.x - particles[j].x
        const dy = p.y - particles[j].y
        const dist = Math.sqrt(dx * dx + dy * dy)
        if (dist < 150) {
          ctx.beginPath()
          ctx.moveTo(p.x, p.y)
          ctx.lineTo(particles[j].x, particles[j].y)
          ctx.strokeStyle = `rgba(30, 64, 175, ${(1 - dist / 150) * 0.08})`
          ctx.stroke()
        }
      }
    }
    animationId = requestAnimationFrame(draw)
  }
  animationId = requestAnimationFrame(draw)

  const resize = () => { w = canvas.width = window.innerWidth; h = canvas.height = window.innerHeight }
  window.addEventListener('resize', resize)
  return () => { cancelAnimationFrame(animationId); window.removeEventListener('resize', resize) }
}

let cleanup: (() => void) | null = null
onMounted(() => { cleanup = initParticles() })
onUnmounted(() => cleanup?.())

async function handleLogin() {
  try {
    await formRef.value.validate()
  } catch {
    return
  }
  loading.value = true
  try {
    const data = await userStore.login(form)
    ElMessage.success('登录成功')
    const redirect = route.query.redirect as string
    if (redirect && redirect.startsWith('/') && !redirect.startsWith('/login')) {
      return router.push(redirect)
    }
    const type = data.user_info?.user_type
    if (type === 'STUDENT') router.push('/admin/student/dashboard')
    else if (type === 'VISITOR') router.push('/admin/chat/sessions')
    else router.push('/admin/dashboard')
  } catch {
    // handled by interceptor
  } finally {
    loading.value = false
  }
}

function goRegister() {
  router.push('/register')
}

function enterGuest() {
  userStore.enterGuestMode()
  router.push('/admin/chat/sessions')
}
</script>

<style scoped>
.login-container {
  position: relative;
  height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
  background: #0A1628;
}

.bg-canvas {
  position: absolute;
  inset: 0;
  z-index: 0;
}

.bg-gradient-overlay {
  position: absolute;
  inset: 0;
  background: radial-gradient(ellipse at 50% 50%, rgba(30, 64, 175, 0.06), transparent 70%);
  z-index: 1;
}

.corner-halo {
  position: absolute;
  width: 500px;
  height: 500px;
  border-radius: 50%;
  filter: blur(120px);
  pointer-events: none;
  z-index: 1;
}

.corner-halo--tl {
  top: -150px;
  left: -150px;
  background: radial-gradient(circle, rgba(30, 64, 175, 0.15), transparent 70%);
}

.corner-halo--br {
  bottom: -150px;
  right: -150px;
  background: radial-gradient(circle, rgba(217, 119, 6, 0.15), transparent 70%);
}

.grid-overlay {
  position: absolute;
  inset: 0;
  z-index: 1;
  background-image:
    linear-gradient(rgba(30, 64, 175, 0.04) 1px, transparent 1px),
    linear-gradient(90deg, rgba(30, 64, 175, 0.04) 1px, transparent 1px);
  background-size: 60px 60px;
  pointer-events: none;
}

.login-card {
  position: relative;
  z-index: 2;
  width: 420px;
  border-radius: 20px;
  overflow: hidden;
  animation: fade-in-up 0.6s ease-out;
}

.card-glow {
  position: absolute;
  inset: -1px;
  border-radius: 20px;
  background: linear-gradient(135deg, #1E40AF, transparent, #D97706, transparent);
  opacity: 0.4;
  animation: pulse-glow 4s ease-in-out infinite;
}

.card-content {
  position: relative;
  padding: 48px 40px 32px;
  background: rgba(10, 22, 40, 0.88);
  backdrop-filter: blur(24px);
  border-radius: 20px;
  border: 1px solid rgba(255, 255, 255, 0.08);
}

.logo-area {
  text-align: center;
  margin-bottom: 36px;
}

.logo-icon {
  display: inline-flex;
  margin-bottom: 16px;
  animation: float 3s ease-in-out infinite;
  filter: drop-shadow(0 0 12px rgba(30, 64, 175, 0.3)));
}

.title {
  font-size: 26px;
  font-weight: 700;
  color: #FFFFFF;
  margin: 0 0 12px;
  letter-spacing: 1px;
}

.subtitle-row {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
}

.subtitle-line {
  display: inline-block;
  width: 24px;
  height: 1px;
  background: linear-gradient(90deg, transparent, #1E40AF);
}

.subtitle-line:last-child {
  background: linear-gradient(90deg, #D97706, transparent);
}

.subtitle-text {
  font-size: 14px;
  color: #1E40AF;
  letter-spacing: 3px;
  font-weight: 500;
}

.login-form {
  margin-bottom: 24px;
}

.login-form :deep(.el-input__wrapper) {
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  box-shadow: none;
  border-radius: 12px;
  transition: var(--transition);
  padding: 4px 12px;
}

.login-form :deep(.el-input__wrapper:hover) {
  border-color: #1E40AF;
  background: rgba(30, 64, 175, 0.05);
}

.login-form :deep(.el-input__wrapper.is-focus) {
  border-color: #1E40AF;
  box-shadow: 0 0 0 3px rgba(30, 64, 175, 0.15);
  background: rgba(30, 64, 175, 0.06);
}

.login-form :deep(.el-input__inner) {
  color: #FFFFFF;
  caret-color: #1E40AF;
}

.login-form :deep(.el-input__prefix-inner) {
  color: #64748B;
}

.login-btn {
  width: 100%;
  height: 48px;
  background: linear-gradient(135deg, #1E40AF, #1E3A8A);
  border: none;
  border-radius: 30px;
  font-size: 16px;
  font-weight: 600;
  letter-spacing: 3px;
  color: white;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  cursor: pointer;
  box-shadow: 0 4px 20px rgba(30, 64, 175, 0.35);
}

.login-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 30px rgba(30, 64, 175, 0.5);
}

.login-btn:active {
  transform: translateY(0);
}

.action-links {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 16px;
}

.link-text {
  font-size: 14px;
  color: #94A3B8;
  cursor: pointer;
  transition: var(--transition);
}

.link-text:hover {
  color: #1E40AF;
}

.guest-link {
  padding: 5px 16px;
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 20px;
  font-size: 13px;
  color: #94A3B8;
  cursor: pointer;
  transition: var(--transition);
}

.guest-link:hover {
  border-color: #1E40AF;
  color: #1E40AF;
  background: rgba(30, 64, 175, 0.08);
}

.footer-info {
  text-align: center;
  font-size: 12px;
  color: #64748B;
}

@media (max-width: 480px) {
  .login-card {
    width: 92vw;
  }

  .card-content {
    padding: 32px 20px 24px;
  }

  .title {
    font-size: 22px;
  }

  .login-btn {
    height: 44px;
    font-size: 15px;
  }
}
</style>
