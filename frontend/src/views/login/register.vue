<template>
  <div class="register-container">
    <canvas ref="canvasRef" class="bg-canvas"></canvas>
    <div class="bg-gradient-overlay"></div>
    <div class="corner-halo corner-halo--tl"></div>
    <div class="corner-halo corner-halo--br"></div>
    <div class="grid-overlay"></div>
    <div class="register-card">
      <div class="card-glow"></div>
      <div class="card-content">
        <div class="logo-area">
          <div class="logo-icon">
            <svg viewBox="0 0 52 52" width="48" height="48">
              <defs>
                <linearGradient id="reg-logo-grad" x1="0%" y1="0%" x2="100%" y2="100%">
                  <stop offset="0%" stop-color="#1E40AF" />
                  <stop offset="100%" stop-color="#D97706" />
                </linearGradient>
              </defs>
              <polygon points="26,2 48,14 48,38 26,50 4,38 4,14" fill="url(#reg-logo-grad)" />
              <text x="26" y="32" text-anchor="middle" fill="white" font-size="22" font-weight="bold">粤</text>
            </svg>
          </div>
          <h1 class="title">注册账号</h1>
          <div class="subtitle-row">
            <span class="subtitle-line"></span>
            <span class="subtitle-text">加入粤教智能服务平台</span>
            <span class="subtitle-line"></span>
          </div>
        </div>
        <el-form ref="formRef" :model="form" :rules="rules" size="large" class="register-form">
          <el-form-item prop="username">
            <el-input v-model="form.username" placeholder="用户名（4-50个字符）" :prefix-icon="UserIcon" />
          </el-form-item>
          <el-form-item prop="real_name">
            <el-input v-model="form.real_name" placeholder="真实姓名" :prefix-icon="UserIcon" />
          </el-form-item>
          <el-form-item prop="phone">
            <el-input v-model="form.phone" placeholder="手机号" :prefix-icon="PhoneIcon" maxlength="11" />
          </el-form-item>
          <el-form-item prop="email">
            <el-input v-model="form.email" placeholder="邮箱（选填）" :prefix-icon="MessageIcon" />
          </el-form-item>
          <el-form-item prop="user_type" class="user-type-item">
            <el-radio-group v-model="form.user_type" class="user-type-group">
              <el-radio value="STUDENT" class="user-type-radio">
                <span class="radio-label">🎓 学生</span>
              </el-radio>
              <el-radio value="VISITOR" class="user-type-radio">
                <span class="radio-label">👤 个人客户</span>
              </el-radio>
            </el-radio-group>
          </el-form-item>
          <el-row :gutter="12">
            <el-col :span="16">
              <el-form-item prop="code">
                <el-input v-model="form.code" placeholder="验证码" :prefix-icon="KeyIcon" />
              </el-form-item>
            </el-col>
            <el-col :span="8">
              <el-button :disabled="codeSending || codeCountdown > 0" class="code-btn" @click="sendCode">
                {{ codeCountdown > 0 ? `${codeCountdown}s` : (codeSending ? '发送中...' : '获取验证码') }}
              </el-button>
            </el-col>
          </el-row>
          <el-form-item prop="password">
            <el-input v-model="form.password" type="password" placeholder="密码（6-50个字符）" :prefix-icon="LockIcon" show-password />
          </el-form-item>
          <el-form-item prop="confirmPassword">
            <el-input v-model="form.confirmPassword" type="password" placeholder="确认密码" :prefix-icon="LockIcon" show-password />
          </el-form-item>
          <el-form-item>
            <el-button :loading="loading" class="register-btn" @click="handleRegister">
              <span v-if="!loading">注 册</span>
              <span v-else>注册中...</span>
            </el-button>
          </el-form-item>
        </el-form>
        <div class="footer-links">
          <span class="link-text" @click="goLogin">已有账号？去登录</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { User, Lock, Phone, Message, Key } from '@element-plus/icons-vue'
import { register as registerApi, sendCode as sendCodeApi } from '@/api/auth'

const UserIcon = User
const LockIcon = Lock
const PhoneIcon = Phone
const MessageIcon = Message
const KeyIcon = Key

const router = useRouter()
const formRef = ref()
const loading = ref(false)
const codeSending = ref(false)
const codeCountdown = ref(0)
const canvasRef = ref<HTMLCanvasElement>()

const form = reactive({
  username: '',
  password: '',
  confirmPassword: '',
  real_name: '',
  phone: '',
  email: '',
  code: '',
  user_type: 'STUDENT',
})

const validatePass = (_rule: any, value: string, callback: any) => {
  if (value === '') callback(new Error('请确认密码'))
  else if (value !== form.password) callback(new Error('两次输入密码不一致'))
  else callback()
}

const rules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 2, max: 50, message: '用户名长度在2-50个字符', trigger: 'blur' },
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, max: 50, message: '密码长度在6-50个字符', trigger: 'blur' },
  ],
  confirmPassword: [
    { required: true, message: '请确认密码', trigger: 'blur' },
    { validator: validatePass, trigger: 'blur' },
  ],
  real_name: [
    { required: true, message: '请输入真实姓名', trigger: 'blur' },
    { max: 50, message: '真实姓名不超过50个字符', trigger: 'blur' },
  ],
  phone: [
    { required: true, message: '请输入手机号', trigger: 'blur' },
    { pattern: /^1\d{10}$/, message: '请输入正确的手机号', trigger: 'blur' },
  ],
  code: [
    { required: true, message: '请输入验证码', trigger: 'blur' },
  ],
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

let timer: ReturnType<typeof setInterval> | null = null

async function sendCode() {
  if (!form.phone) {
    ElMessage.warning('请先输入手机号')
    return
  }
  codeSending.value = true
  try {
    await sendCodeApi({ target: form.phone, type: 'register' })
    ElMessage.success('验证码已发送')
    codeCountdown.value = 60
    timer = setInterval(() => {
      codeCountdown.value--
      if (codeCountdown.value <= 0 && timer) {
        clearInterval(timer)
        timer = null
      }
    }, 1000)
  } catch {
    // handled by interceptor
  } finally {
    codeSending.value = false
  }
}

async function handleRegister() {
  await formRef.value.validate()
  loading.value = true
  try {
    await registerApi({
      username: form.username,
      password: form.password,
      real_name: form.real_name,
      phone: form.phone,
      email: form.email || undefined,
      code: form.code,
      user_type: form.user_type,
    })
    ElMessage.success('注册成功，请登录')
    router.push('/login')
  } catch {
    // handled by interceptor
  } finally {
    loading.value = false
  }
}

function goLogin() {
  router.push('/login')
}
</script>

<style scoped>
.register-container {
  position: relative;
  min-height: 100vh;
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

.register-card {
  position: relative;
  z-index: 2;
  width: 460px;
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
  padding: 40px 36px 28px;
  background: rgba(10, 22, 40, 0.88);
  backdrop-filter: blur(24px);
  border-radius: 20px;
  border: 1px solid rgba(255, 255, 255, 0.08);
}

.logo-area {
  text-align: center;
  margin-bottom: 28px;
}

.logo-icon {
  display: inline-flex;
  margin-bottom: 12px;
  animation: float 3s ease-in-out infinite;
  filter: drop-shadow(0 0 12px rgba(30, 64, 175, 0.3)));
}

.title {
  font-size: 24px;
  font-weight: 700;
  color: #FFFFFF;
  margin: 0 0 10px;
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
  font-size: 13px;
  color: #1E40AF;
  letter-spacing: 2px;
  font-weight: 500;
}

.register-form :deep(.el-input__wrapper) {
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  box-shadow: none;
  border-radius: 12px;
  transition: var(--transition);
  padding: 4px 12px;
}

.register-form :deep(.el-input__wrapper:hover) {
  border-color: #1E40AF;
  background: rgba(30, 64, 175, 0.05);
}

.register-form :deep(.el-input__wrapper.is-focus) {
  border-color: #1E40AF;
  box-shadow: 0 0 0 3px rgba(30, 64, 175, 0.15);
  background: rgba(30, 64, 175, 0.06);
}

.register-form :deep(.el-input__inner) {
  color: #FFFFFF;
  caret-color: #1E40AF;
}

.register-form :deep(.el-input__prefix-inner) {
  color: #64748B;
}

.user-type-item {
  margin-bottom: 18px;
}

.user-type-item :deep(.el-form-item__content) {
  justify-content: center;
}

.user-type-group {
  display: flex;
  gap: 16px;
  width: 100%;
}

.user-type-radio {
  flex: 1;
}

.user-type-radio :deep(.el-radio__input) {
  position: absolute;
  opacity: 0;
  width: 0;
  height: 0;
  overflow: hidden;
  pointer-events: none;
}

.user-type-radio :deep(.el-radio__label) {
  display: block;
  padding: 0;
}

.radio-label {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 44px;
  border-radius: 12px;
  border: 1px solid rgba(255, 255, 255, 0.1);
  background: rgba(255, 255, 255, 0.03);
  font-size: 14px;
  color: #94A3B8;
  transition: all 0.3s;
  cursor: pointer;
}

.user-type-radio.is-checked :deep(.radio-label) {
  border-color: #1E40AF;
  background: rgba(30, 64, 175, 0.1);
  color: #fff;
  box-shadow: 0 0 0 3px rgba(30, 64, 175, 0.15);
}

.user-type-radio :deep(.radio-label):hover {
  border-color: rgba(30, 64, 175, 0.3);
  background: rgba(30, 64, 175, 0.05);
}

.code-btn {
  width: 100%;
  height: 44px;
  background: rgba(30, 64, 175, 0.12);
  border: 1px solid rgba(30, 64, 175, 0.25);
  border-radius: 12px;
  color: #1E40AF;
  font-size: 13px;
  transition: var(--transition);
  cursor: pointer;
}

.code-btn:hover {
  background: rgba(30, 64, 175, 0.2);
  border-color: #1E40AF;
}

.code-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.register-btn {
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

.register-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 30px rgba(30, 64, 175, 0.5);
}

.register-btn:active {
  transform: translateY(0);
}

.footer-links {
  text-align: center;
  margin-top: 4px;
}

.link-text {
  font-size: 14px;
  color: #94A3B8;
  cursor: pointer;
  transition: var(--transition);
}

.link-text:hover {
  color: #1E40AF;
  text-decoration: underline;
}

@media (max-width: 480px) {
  .register-card {
    width: 92vw;
  }

  .card-content {
    padding: 28px 16px 24px;
  }

  .title {
    font-size: 20px;
  }

  .register-btn {
    height: 44px;
    font-size: 15px;
  }

  .user-type-group {
    flex-direction: column;
    gap: 8px;
  }
}
</style>
