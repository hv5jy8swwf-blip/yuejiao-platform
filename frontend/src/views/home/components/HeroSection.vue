<template>
  <section class="hero">
    <canvas ref="canvasRef" class="hero-canvas"></canvas>
    <div class="hero-bg-gradient"></div>
    <div class="corner-halo corner-halo--tl"></div>
    <div class="corner-halo corner-halo--br"></div>
    <div class="grid-overlay"></div>
    <div class="hero-content">
      <div class="hero-text">
        <div class="hero-badge">
          <span class="badge-line"></span>
          <span>AI 赋能 · 智慧教育</span>
          <span class="badge-line"></span>
        </div>
        <h1 class="hero-title">
          <span class="hero-title-main">粤教智能服务平台</span>
          <span class="hero-title-sub">让教育更智能 让未来更可期</span>
        </h1>
        <p class="hero-desc">
          基于大语言模型与知识图谱技术，为国际教育、智慧教育提供全场景智能化解决方案，助力客户服务、企业管理、学生成长全面升级
        </p>
        <div class="hero-actions">
          <button class="btn-primary" @click="goChat">立即体验智能服务</button>
          <button class="btn-secondary">了解更多</button>
        </div>
        <div class="hero-stats">
          <div class="stat-card" v-for="s in stats" :key="s.label">
            <span class="stat-value">{{ s.value }}</span>
            <span class="stat-label">{{ s.label }}</span>
          </div>
        </div>
      </div>
    </div>
  </section>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const canvasRef = ref<HTMLCanvasElement>()

const stats = [
  { value: '10,000+', label: '累计服务人次' },
  { value: '98.6%', label: 'AI回答准确率' },
  { value: '<1秒', label: '平均响应时间' },
]

function goChat() {
  router.push('/login')
}

let animationId = 0

function initParticles() {
  const canvas = canvasRef.value!
  const ctx = canvas.getContext('2d')!
  let w = canvas.width = window.innerWidth
  let h = canvas.height = window.innerHeight
  const colors = ['rgba(59, 130, 246, ', 'rgba(217, 119, 6, ', 'rgba(255, 255, 255, ']
  const particles: { x: number; y: number; vx: number; vy: number; size: number; alpha: number; color: string }[] = []
  const count = 80

  for (let i = 0; i < count; i++) {
    particles.push({
      x: Math.random() * w,
      y: Math.random() * h,
      vx: (Math.random() - 0.5) * 0.3,
      vy: (Math.random() - 0.5) * 0.3,
      size: Math.random() * 4 + 2,
      alpha: Math.random() * 0.35 + 0.1,
      color: colors[Math.floor(Math.random() * colors.length)],
    })
  }

  function draw() {
    ctx.clearRect(0, 0, w, h)
    particles.forEach((p, i) => {
      p.x += p.vx
      p.y += p.vy
      if (p.x < 0 || p.x > w) p.vx *= -1
      if (p.y < 0 || p.y > h) p.vy *= -1

      const breath = 0.5 + 0.5 * Math.sin(Date.now() / 3000 + i)
      ctx.beginPath()
      ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2)
      ctx.fillStyle = `${p.color}${p.alpha * breath})`
      ctx.fill()

      for (let j = i + 1; j < particles.length; j++) {
        const dx = p.x - particles[j].x
        const dy = p.y - particles[j].y
        const dist = Math.sqrt(dx * dx + dy * dy)
        if (dist < 150) {
          ctx.beginPath()
          ctx.moveTo(p.x, p.y)
          ctx.lineTo(particles[j].x, particles[j].y)
          ctx.strokeStyle = `rgba(59, 130, 246, ${(1 - dist / 150) * 0.06})`
          ctx.stroke()
        }
      }
    })
    animationId = requestAnimationFrame(draw)
  }
  draw()

  const resize = () => { w = canvas.width = window.innerWidth; h = canvas.height = window.innerHeight }
  window.addEventListener('resize', resize)
  return () => { cancelAnimationFrame(animationId); window.removeEventListener('resize', resize) }
}

let cleanup: (() => void) | null = null
onMounted(() => { cleanup = initParticles() })
onUnmounted(() => cleanup?.())
</script>

<style scoped>
.hero {
  position: relative;
  min-height: 100vh;
  display: flex;
  align-items: center;
  background: #0A1628;
  overflow: hidden;
}

.hero-canvas {
  position: absolute;
  inset: 0;
  z-index: 0;
}

.hero-bg-gradient {
  position: absolute;
  inset: 0;
  background: radial-gradient(ellipse at 50% 50%, rgba(59, 130, 246, 0.05), transparent 70%);
  z-index: 1;
}

.corner-halo {
  position: absolute;
  width: 600px;
  height: 600px;
  border-radius: 50%;
  filter: blur(150px);
  pointer-events: none;
  z-index: 1;
}

.corner-halo--tl {
  top: -200px;
  left: -200px;
  background: radial-gradient(circle, rgba(6, 182, 212, 0.12), transparent 70%);
}

.corner-halo--br {
  bottom: -200px;
  right: -200px;
  background: radial-gradient(circle, rgba(139, 92, 246, 0.12), transparent 70%);
}

.grid-overlay {
  position: absolute;
  inset: 0;
  z-index: 1;
  background-image:
    linear-gradient(rgba(6, 182, 212, 0.04) 1px, transparent 1px),
    linear-gradient(90deg, rgba(6, 182, 212, 0.04) 1px, transparent 1px);
  background-size: 60px 60px;
  pointer-events: none;
}

.hero-content {
  position: relative;
  z-index: 2;
  margin: 0 auto;
  padding: 120px 40px 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  width: 100%;
}

.hero-text {
  max-width: 640px;
  text-align: center;
  animation: fade-in-up 0.8s ease-out;
}

.hero-badge {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  margin-bottom: 16px;
  font-size: 15px;
  color: #3B82F6;
  letter-spacing: 4px;
  font-weight: 500;
}

.badge-line {
  display: inline-block;
  width: 24px;
  height: 1px;
  background: linear-gradient(90deg, transparent, #3B82F6);
}

.badge-line:last-child {
  background: linear-gradient(90deg, #D97706, transparent);
}

.hero-title {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  margin-bottom: 24px;
}

.hero-title-main {
  font-size: 46px;
  font-weight: 700;
  color: #fff;
  line-height: 1.2;
  text-shadow: 0 2px 20px rgba(0, 0, 0, 0.3);
}

.hero-title-sub {
  font-size: 32px;
  font-weight: 700;
  color: rgba(255, 255, 255, 0.9);
  line-height: 1.3;
}

.hero-desc {
  font-size: 15px;
  color: #94A3B8;
  line-height: 1.8;
  margin: 0 auto 36px;
  max-width: 520px;
}

.hero-actions {
  display: flex;
  gap: 16px;
  margin-bottom: 48px;
  justify-content: center;
}

.btn-primary {
  padding: 14px 36px;
  background: linear-gradient(135deg, #1E40AF, #D97706);
  border: none;
  border-radius: 30px;
  color: #fff;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
  box-shadow: 0 4px 20px rgba(217, 119, 6, 0.4);
  white-space: nowrap;
}

.btn-primary:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 30px rgba(217, 119, 6, 0.5);
}

.btn-secondary {
  padding: 14px 32px;
  background: transparent;
  border: 1px solid rgba(255, 255, 255, 0.3);
  border-radius: 30px;
  color: #fff;
  font-size: 16px;
  cursor: pointer;
  transition: all 0.3s;
  white-space: nowrap;
}

.btn-secondary:hover {
  border-color: #fff;
  background: rgba(255, 255, 255, 0.08);
}

.hero-stats {
  display: flex;
  gap: 40px;
  justify-content: center;
}

.stat-card {
  background: rgba(255, 255, 255, 0.04);
  backdrop-filter: blur(8px);
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 12px;
  padding: 16px 24px;
  min-width: 120px;
  display: flex;
  flex-direction: column;
  animation: fade-in-up 0.6s ease-out forwards;
  opacity: 0;
}

.stat-card:nth-child(1) { animation-delay: 0.3s; }
.stat-card:nth-child(2) { animation-delay: 0.5s; }
.stat-card:nth-child(3) { animation-delay: 0.7s; }

.stat-value {
  font-size: 28px;
  font-weight: 700;
  color: #fff;
  line-height: 1.2;
}

.stat-label {
  font-size: 12px;
  color: #94A3B8;
  margin-top: 4px;
}


</style>
