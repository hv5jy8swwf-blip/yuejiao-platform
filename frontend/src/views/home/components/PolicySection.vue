<template>
  <section id="policy" class="section">
    <div class="section-inner">
      <div class="section-header">
        <div class="section-badge">
          <span class="badge-line"></span>
          <span>留学政策</span>
          <span class="badge-line"></span>
        </div>
        <h2 class="section-title">全球留学政策库</h2>
        <p class="section-desc">
          实时更新的各国留学政策信息库，提供签证政策、院校申请、奖学金等全方位信息查询
        </p>
      </div>
      <div class="policy-grid">
        <div v-for="p in policies" :key="p.country" class="policy-card">
          <div class="policy-flag">{{ p.flag }}</div>
          <h3 class="policy-country">{{ p.country }}</h3>
          <ul class="policy-info">
            <li v-for="item in p.items" :key="item">{{ item }}</li>
          </ul>
          <button class="policy-btn">查看详情</button>
        </div>
      </div>
    </div>
  </section>
</template>

<script setup lang="ts">
const policies = [
  { flag: '🇩🇪', country: '德国', items: ['双元制留学签证', '大学直通车项目', '语言+留学签证', '毕业后工签18个月'] },
  { flag: '🇸🇬', country: '新加坡', items: ['学生签证（STP）', '国际学生奖学金', '陪读签证政策', '毕业后找工作签证'] },
  { flag: '🇬🇧', country: '英国', items: ['Tier 4 学生签证', 'PSW毕业生工签', '短期语言学习签证', '精英奖学金计划'] },
  { flag: '🇦🇺', country: '澳大利亚', items: ['学生签证（500类）', '毕业生临时签证', 'TAFE职业课程', '偏远地区加分政策'] },
]
</script>

<style scoped>
.section {
  padding: 100px 40px;
  position: relative;
  background: rgba(217, 119, 6, 0.02);
}

.section-inner {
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
  margin: 0 0 16px;
}

.section-desc {
  font-size: 15px;
  color: #94A3B8;
  line-height: 1.8;
  max-width: 600px;
  margin: 0 auto;
}

.policy-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 24px;
}

.policy-card {
  background: rgba(255, 255, 255, 0.03);
  border: 1px solid rgba(255, 255, 255, 0.06);
  border-radius: 16px;
  padding: 28px 24px;
  transition: all 0.3s;
  display: flex;
  flex-direction: column;
}

.policy-card:hover {
  background: rgba(217, 119, 6, 0.04);
  border-color: rgba(217, 119, 6, 0.15);
  transform: translateY(-4px);
}

.policy-flag {
  font-size: 36px;
  margin-bottom: 12px;
}

.policy-country {
  font-size: 18px;
  font-weight: 600;
  color: #fff;
  margin: 0 0 16px;
}

.policy-info {
  list-style: none;
  padding: 0;
  margin: 0 0 20px;
  flex: 1;
}

.policy-info li {
  font-size: 13px;
  color: #94A3B8;
  padding: 6px 0;
  border-bottom: 1px solid rgba(255, 255, 255, 0.04);
  position: relative;
  padding-left: 16px;
}

.policy-info li::before {
  content: '›';
  position: absolute;
  left: 0;
  color: #3B82F6;
  font-weight: bold;
}

.policy-btn {
  padding: 8px 0;
  background: transparent;
  border: 1px solid rgba(255, 255, 255, 0.15);
  border-radius: 20px;
  color: #CBD5E1;
  font-size: 13px;
  cursor: pointer;
  transition: all 0.3s;
}

.policy-btn:hover {
  border-color: #3B82F6;
  color: #3B82F6;
  background: rgba(59, 130, 246, 0.06);
}
</style>
