<template>
  <section class="cta-section">
    <div class="cta-inner">
      <div class="cta-glow"></div>
      <h2 class="cta-title">立即体验智能客服</h2>
      <p class="cta-desc">7×24 小时在线，随时为您解答</p>
      <div class="cta-actions">
        <button class="cta-btn-primary" @click="goChat">立即咨询</button>
        <button class="cta-btn-secondary">了解更多</button>
      </div>
    </div>
  </section>
</template>

<script setup lang="ts">
import { useRouter } from 'vue-router'

const router = useRouter()

function goChat() {
  router.push('/login')
}
</script>

<style scoped>
.cta-section {
  padding: 100px 40px;
  position: relative;
  z-index: 1;
}

.cta-inner {
  max-width: 700px;
  margin: 0 auto;
  text-align: center;
  position: relative;
}

.cta-glow {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  width: 500px;
  height: 200px;
  background: radial-gradient(ellipse, rgba(245, 158, 11, 0.08), transparent 70%);
  pointer-events: none;
}

.cta-title {
  font-size: 36px;
  font-weight: 700;
  color: #fff;
  margin: 0 0 12px;
  position: relative;
}

.cta-desc {
  font-size: 16px;
  color: #94A3B8;
  margin: 0 0 40px;
  position: relative;
}

.cta-actions {
  display: flex;
  gap: 16px;
  justify-content: center;
  position: relative;
}

.cta-btn-primary {
  padding: 14px 40px;
  background: linear-gradient(135deg, #F59E0B 0%, #D97706 100%);
  border: none;
  border-radius: 30px;
  color: #fff;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 4px 20px rgba(217, 119, 6, 0.4);
}

.cta-btn-primary:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 30px rgba(217, 119, 6, 0.5);
}

.cta-btn-secondary {
  padding: 14px 32px;
  background: transparent;
  border: 1px solid rgba(255, 255, 255, 0.3);
  border-radius: 30px;
  color: #fff;
  font-size: 16px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.cta-btn-secondary:hover {
  border-color: #fff;
  background: rgba(255, 255, 255, 0.08);
}

@media (max-width: 768px) {
  .cta-section {
    padding: 60px 20px;
  }
  .cta-title {
    font-size: 28px;
  }
  .cta-actions {
    flex-direction: column;
    align-items: center;
  }
}
</style>
