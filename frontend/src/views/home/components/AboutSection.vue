<template>
  <section id="about" class="section">
    <div class="section-inner">
      <div class="about-layout">
        <div class="about-text">
          <div class="section-badge">
            <span class="badge-line"></span>
            <span>关于我们</span>
            <span class="badge-line"></span>
          </div>
          <h2 class="section-title">广东省教育服务有限公司</h2>
          <p class="about-desc">
            广东省教育服务有限公司成立于2005年，是经广东省教育厅批准、工商局注册的专业教育服务机构。
          </p>
          <p class="about-desc">
            公司致力于国际教育交流与合作，提供留学咨询、语言培训、国际课程、校企合作等全方位教育服务。
            累计服务超过10,000名学生，与德国、新加坡、英国、澳大利亚等国家的50+所院校建立了长期合作关系。
          </p>
          <div class="about-stats">
            <div v-for="s in stats" :key="s.label" class="about-stat">
              <span class="about-stat-value">{{ s.value }}</span>
              <span class="about-stat-label">{{ s.label }}</span>
            </div>
          </div>
        </div>
        <div class="about-visual">
          <div class="about-card">
            <h4>联系我们</h4>
            <div class="contact-item">
              <span class="contact-icon">📞</span>
              <span>020-88888888</span>
            </div>
            <div class="contact-item">
              <span class="contact-icon">📧</span>
              <span>contact@gdedu.com</span>
            </div>
            <div class="contact-item">
              <span class="contact-icon">📍</span>
              <span>广东省广州市天河区</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </section>
</template>

<script setup lang="ts">
const stats = [
  { value: '2005', label: '成立年份' },
  { value: '10,000+', label: '服务学生' },
  { value: '50+', label: '合作院校' },
  { value: '98.6%', label: '客户满意度' },
]
</script>

<style scoped>
.section {
  padding: 100px 40px;
  position: relative;
}

.section-inner {
  max-width: 1100px;
  margin: 0 auto;
}

.about-layout {
  display: flex;
  gap: 60px;
  align-items: center;
}

.about-text {
  flex: 1;
}

.section-badge {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 12px;
  font-size: 14px;
  color: #3B82F6;
  letter-spacing: 3px;
  font-weight: 500;
}

.badge-line {
  display: inline-block;
  width: 20px;
  height: 1px;
  background: linear-gradient(90deg, transparent, #3B82F6);
}

.badge-line:last-child {
  background: linear-gradient(90deg, #D97706, transparent);
}

.section-title {
  font-size: 32px;
  font-weight: 700;
  color: #fff;
  margin: 0 0 20px;
}

.about-desc {
  font-size: 14px;
  color: #94A3B8;
  line-height: 1.8;
  margin: 0 0 16px;
}

.about-stats {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  margin-top: 32px;
}

.about-stat {
  text-align: center;
  padding: 16px 8px;
  background: rgba(255, 255, 255, 0.03);
  border: 1px solid rgba(255, 255, 255, 0.06);
  border-radius: 12px;
}

.about-stat-value {
  display: block;
  font-size: 22px;
  font-weight: 700;
  color: #fff;
  margin-bottom: 4px;
}

.about-stat-label {
  font-size: 11px;
  color: #64748B;
}

.about-visual {
  width: 320px;
  flex-shrink: 0;
}

.about-card {
  background: rgba(30, 58, 138, 0.4);
  backdrop-filter: blur(12px);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 16px;
  padding: 32px 28px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.2);
}

.about-card h4 {
  font-size: 18px;
  font-weight: 600;
  color: #fff;
  margin: 0 0 20px;
  text-align: center;
}

.contact-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px 0;
  font-size: 14px;
  color: #CBD5E1;
  border-bottom: 1px solid rgba(255, 255, 255, 0.06);
}

.contact-item:last-child {
  border-bottom: none;
}

.contact-icon {
  font-size: 18px;
}
</style>
