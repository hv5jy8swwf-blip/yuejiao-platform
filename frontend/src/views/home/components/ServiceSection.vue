<template>
  <section id="service" class="service-section">
    <div class="service-inner">
      <div class="section-header">
        <div class="section-badge">
          <span class="badge-line"></span>
          <span>智能客服</span>
          <span class="badge-line"></span>
        </div>
        <h2 class="section-title">
          <span class="title-gradient">7×24 小时 AI 智能客服</span>
        </h2>
        <p class="section-desc">
          基于大语言模型与知识图谱技术，打造 7×24 小时智能客服系统。<br>
          支持多轮对话、知识库问答、意图识别，为企业提供专业、高效、智能的客户服务体验。
        </p>
      </div>

      <div class="features-grid">
        <div v-for="(f, i) in features" :key="f.title" class="feature-card" :style="{ animationDelay: `${i * 0.1}s` }">
          <div class="feature-icon-wrapper" :style="{ background: f.gradient }" v-html="f.iconSvg"></div>
          <h3 class="feature-title">{{ f.title }}</h3>
          <p class="feature-desc">{{ f.desc }}</p>
        </div>
      </div>

      <div class="stats-row">
        <div v-for="(s, i) in stats" :key="s.label" class="stat-item" :style="{ animationDelay: `${i * 0.1 + 0.6}s` }">
          <span class="stat-value">{{ s.value }}</span>
          <span class="stat-label">{{ s.label }}</span>
        </div>
      </div>
    </div>
  </section>
</template>

<script setup lang="ts">
const features = [
  {
    title: '多轮对话',
    desc: '支持上下文记忆的多轮对话，准确理解用户意图',
    gradient: 'linear-gradient(135deg, #06B6D4, #0891B2)',
    iconSvg: '<svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="white" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>',
  },
  {
    title: '知识库问答',
    desc: '对接企业知识库，提供精准的业务知识解答',
    gradient: 'linear-gradient(135deg, #10B981, #059669)',
    iconSvg: '<svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="white" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/></svg>',
  },
  {
    title: '意图识别',
    desc: '自动识别用户意图，智能分配对应服务',
    gradient: 'linear-gradient(135deg, #F59E0B, #D97706)',
    iconSvg: '<svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="white" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/></svg>',
  },
  {
    title: '人机协作',
    desc: '复杂问题自动转接人工客服，无缝衔接',
    gradient: 'linear-gradient(135deg, #8B5CF6, #7C3AED)',
    iconSvg: '<svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="white" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>',
  },
]

const stats = [
  { value: '10,000+', label: '累计服务人次' },
  { value: '98.6%', label: 'AI 回答准确率' },
  { value: '< 1 秒', label: '平均响应时间' },
  { value: '7×24h', label: '全天候服务' },
]
</script>

<style scoped>
.service-section {
  padding: 100px 40px;
  position: relative;
  z-index: 1;
}

.service-inner {
  max-width: 1100px;
  margin: 0 auto;
}

.section-header {
  text-align: center;
  margin-bottom: 60px;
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
  font-size: 42px;
  font-weight: 700;
  margin: 0 0 20px;
  line-height: 1.3;
}

.title-gradient {
  background: linear-gradient(90deg, #FFFFFF 0%, #06B6D4 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  text-shadow: none;
  filter: drop-shadow(0 0 20px rgba(6, 182, 212, 0.3));
}

.section-desc {
  font-size: 16px;
  color: #94A3B8;
  line-height: 1.8;
  max-width: 600px;
  margin: 0 auto;
}

.features-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 24px;
  margin-bottom: 48px;
}

.feature-card {
  background: rgba(255, 255, 255, 0.05);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 16px;
  padding: 32px 24px;
  text-align: center;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.2);
  transition: all 0.3s ease;
  animation: fade-in-up 0.6s ease-out forwards;
  opacity: 0;
}

.feature-card:hover {
  transform: translateY(-4px);
  border-color: rgba(6, 182, 212, 0.3);
  box-shadow: 0 12px 40px rgba(0, 0, 0, 0.3), 0 0 30px rgba(6, 182, 212, 0.08);
}

.feature-icon-wrapper {
  width: 56px;
  height: 56px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 16px;
}

.feature-icon-wrapper svg {
  display: block;
}

.feature-title {
  font-size: 18px;
  font-weight: 600;
  color: #fff;
  margin: 0 0 8px;
}

.feature-desc {
  font-size: 13px;
  color: #94A3B8;
  line-height: 1.6;
  margin: 0 auto;
  max-width: 200px;
}

.stats-row {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 48px;
  padding: 40px 0 0;
}

.stat-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
  position: relative;
  animation: fade-in-up 0.6s ease-out forwards;
  opacity: 0;
}

.stat-item:not(:last-child)::after {
  content: '';
  position: absolute;
  right: -24px;
  top: 50%;
  transform: translateY(-50%);
  width: 1px;
  height: 32px;
  background: rgba(255, 255, 255, 0.1);
}

.stat-value {
  font-size: 32px;
  font-weight: 700;
  background: linear-gradient(135deg, #06B6D4 0%, #3B82F6 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  line-height: 1.2;
}

.stat-label {
  font-size: 14px;
  color: #94A3B8;
}

@media (max-width: 1024px) {
  .features-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 768px) {
  .service-section {
    padding: 60px 20px;
  }
  .section-title {
    font-size: 28px;
  }
  .features-grid {
    grid-template-columns: 1fr;
  }
  .stats-row {
    flex-wrap: wrap;
    gap: 24px;
  }
  .stat-item:not(:last-child)::after {
    display: none;
  }
}
</style>
