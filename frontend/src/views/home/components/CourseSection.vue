<template>
  <section id="courses" class="section">
    <div class="section-inner">
      <div class="section-header">
        <div class="section-badge">
          <span class="badge-line"></span>
          <span>课程项目</span>
          <span class="badge-line"></span>
        </div>
        <h2 class="section-title">多元化国际教育课程</h2>
        <p class="section-desc">
          覆盖德国双元制、新加坡留学、国际预科等多元化项目，AI智能匹配推荐最适合学生的教育路径
        </p>
      </div>
      <div class="courses-grid">
        <div v-for="c in courses" :key="c.title" class="course-card">
          <div class="course-image">{{ c.icon }}</div>
          <div class="course-body">
            <h3 class="course-title">{{ c.title }}</h3>
            <p class="course-desc">{{ c.desc }}</p>
            <div class="course-tags">
              <span v-for="tag in c.tags" :key="tag" class="course-tag">{{ tag }}</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </section>
</template>

<script setup lang="ts">
const courses = [
  { icon: '🇩🇪', title: '德国双元制', desc: '理论与实践结合的职业教育模式，带薪学习+企业实训，毕业后获得德国认证职业资格。', tags: ['职业教育', '带薪学习', '德国认证'] },
  { icon: '🇸🇬', title: '新加坡留学', desc: '亚洲教育中心，英联邦教育体系，双语环境，适合不同年龄段学生的优质留学选择。', tags: ['英联邦体系', '双语环境', '亚洲教育中心'] },
  { icon: '🇬🇧', title: '国际预科', desc: '衔接海外名校的桥梁课程，全面提升学术英语能力和专业基础，确保顺利过渡。', tags: ['桥梁课程', '学术英语', '名校衔接'] },
  { icon: '🌐', title: '语言培训', desc: '雅思、托福等标准化考试培训，中外教联合授课，个性化学习方案。', tags: ['雅思', '托福', '个性化'] },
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

.courses-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 24px;
}

.course-card {
  display: flex;
  gap: 20px;
  background: rgba(255, 255, 255, 0.03);
  border: 1px solid rgba(255, 255, 255, 0.06);
  border-radius: 16px;
  padding: 28px;
  transition: all 0.3s;
}

.course-card:hover {
  background: rgba(217, 119, 6, 0.04);
  border-color: rgba(217, 119, 6, 0.15);
  transform: translateY(-4px);
}

.course-image {
  font-size: 40px;
  flex-shrink: 0;
  width: 64px;
  height: 64px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(255, 255, 255, 0.04);
  border-radius: 12px;
}

.course-body {
  flex: 1;
}

.course-title {
  font-size: 18px;
  font-weight: 600;
  color: #fff;
  margin: 0 0 8px;
}

.course-desc {
  font-size: 13px;
  color: #94A3B8;
  line-height: 1.7;
  margin: 0 0 12px;
}

.course-tags {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.course-tag {
  padding: 3px 10px;
  font-size: 11px;
  border-radius: 12px;
  background: rgba(59, 130, 246, 0.1);
  color: #3B82F6;
  border: 1px solid rgba(59, 130, 246, 0.15);
}
</style>
