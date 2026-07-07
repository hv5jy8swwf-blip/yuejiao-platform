<template>
  <section class="scenarios-section">
    <div class="scenarios-inner">
      <div class="section-header">
        <div class="section-badge">
          <span class="badge-line"></span>
          <span>应用场景</span>
          <span class="badge-line"></span>
        </div>
        <h2 class="section-title">覆盖全场景客户服务</h2>
      </div>
      <div class="scenarios-grid">
        <div v-for="(s, i) in scenarios" :key="s.label" class="scenario-card" :style="{ animationDelay: `${i * 0.08}s` }">
          <div class="scenario-icon-wrapper" :style="{ background: s.gradient }" v-html="s.iconSvg"></div>
          <span class="scenario-label">{{ s.label }}</span>
        </div>
      </div>
    </div>
  </section>
</template>

<script setup lang="ts">
const scenarios = [
  {
    label: '留学咨询',
    gradient: 'linear-gradient(135deg, #06B6D4, #0891B2)',
    iconSvg: '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="white" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><path d="M16.24 7.76l-2.12 6.36-6.36 2.12 2.12-6.36z"/></svg>',
  },
  {
    label: '课程推荐',
    gradient: 'linear-gradient(135deg, #10B981, #059669)',
    iconSvg: '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="white" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/></svg>',
  },
  {
    label: '政策查询',
    gradient: 'linear-gradient(135deg, #3B82F6, #2563EB)',
    iconSvg: '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="white" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/></svg>',
  },
  {
    label: '活动报名',
    gradient: 'linear-gradient(135deg, #F59E0B, #D97706)',
    iconSvg: '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="white" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="18" rx="2" ry="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/><path d="M9 16l2 2 4-4"/></svg>',
  },
  {
    label: '售后问题',
    gradient: 'linear-gradient(135deg, #8B5CF6, #7C3AED)',
    iconSvg: '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="white" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M22 12h-4l-3 9L9 3l-3 9H2"/></svg>',
  },
  {
    label: '常见问题',
    gradient: 'linear-gradient(135deg, #14B8A6, #0D9488)',
    iconSvg: '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="white" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>',
  },
]
</script>

<style scoped>
.scenarios-section {
  padding: 80px 40px;
  position: relative;
  z-index: 1;
}

.scenarios-inner {
  max-width: 1100px;
  margin: 0 auto;
}

.section-header {
  text-align: center;
  margin-bottom: 48px;
}

.section-badge {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  margin-bottom: 12px;
  font-size: 14px;
  color: #06B6D4;
  letter-spacing: 4px;
  font-weight: 500;
}

.badge-line {
  display: inline-block;
  width: 24px;
  height: 1px;
  background: linear-gradient(90deg, transparent, #06B6D4);
}

.badge-line:last-child {
  background: linear-gradient(90deg, #06B6D4, transparent);
}

.section-title {
  font-size: 32px;
  font-weight: 700;
  color: #fff;
  margin: 0;
}

.scenarios-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
}

.scenario-card {
  display: flex;
  align-items: center;
  gap: 16px;
  background: rgba(255, 255, 255, 0.04);
  backdrop-filter: blur(8px);
  -webkit-backdrop-filter: blur(8px);
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 12px;
  padding: 20px 24px;
  transition: all 0.3s ease;
  animation: fade-in-up 0.5s ease-out forwards;
  opacity: 0;
  cursor: default;
}

.scenario-card:hover {
  transform: translateY(-2px);
  border-color: rgba(6, 182, 212, 0.2);
  background: rgba(255, 255, 255, 0.07);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.15);
}

.scenario-icon-wrapper {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.scenario-icon-wrapper svg {
  display: block;
}

.scenario-label {
  font-size: 15px;
  font-weight: 500;
  color: rgba(255, 255, 255, 0.9);
}

@media (max-width: 1024px) {
  .scenarios-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 768px) {
  .scenarios-section {
    padding: 60px 20px;
  }
  .section-title {
    font-size: 24px;
  }
  .scenarios-grid {
    grid-template-columns: 1fr;
  }
}
</style>
