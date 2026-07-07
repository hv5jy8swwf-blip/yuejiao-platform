<template>
  <footer class="footer">
    <div class="footer-inner">
      <div class="footer-grid">
        <div class="footer-col">
          <div class="footer-logo">
            <svg viewBox="0 0 48 48" width="32" height="32">
              <defs>
                <linearGradient id="footer-logo" x1="0%" y1="0%" x2="100%" y2="100%">
                  <stop offset="0%" stop-color="#3B82F6" />
                  <stop offset="100%" stop-color="#D97706" />
                </linearGradient>
              </defs>
              <polygon points="24,3 44,14 44,34 24,45 4,34 4,14" fill="url(#footer-logo)" />
              <text x="24" y="30" text-anchor="middle" fill="white" font-size="18" font-weight="bold">粤</text>
            </svg>
            <span class="footer-brand">粤教智能服务平台</span>
          </div>
          <p class="footer-desc">基于大语言模型与知识图谱技术，为国际教育、智慧教育提供全场景智能化解决方案。</p>
          <div class="footer-contact">
            <span>电话：020-88888888</span>
            <span>邮箱：contact@gdedu.com</span>
            <span>地址：广东省广州市天河区</span>
          </div>
        </div>
        <div class="footer-col">
          <h4 class="footer-heading">快速导航</h4>
          <div class="footer-links">
            <a>关于我们</a>
            <a>课程项目</a>
            <a>留学政策</a>
            <a>新闻资讯</a>
            <a>联系我们</a>
          </div>
        </div>
        <div class="footer-col">
          <h4 class="footer-heading">关注我们</h4>
          <div class="footer-social">
            <div class="qr-placeholder">公众号</div>
            <div class="social-icons">
              <span class="social-icon" title="微信">💬</span>
              <span class="social-icon" title="微博">📢</span>
              <span class="social-icon" title="抖音">🎵</span>
            </div>
          </div>
        </div>
      </div>
    </div>
    <div class="footer-bottom">
      <span>Copyright © 2026 广东省教育服务有限公司 版权所有</span>
    </div>
  </footer>
</template>

<style scoped>
.footer {
  background: #0A1628;
  border-top: 1px solid rgba(255, 255, 255, 0.06);
  position: relative;
  z-index: 2;
}

.footer-inner {
  max-width: 1200px;
  margin: 0 auto;
  padding: 40px 32px 24px;
}

.footer-grid {
  display: grid;
  grid-template-columns: 1.5fr 1fr 1fr;
  gap: 40px;
}

.footer-logo {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 12px;
}

.footer-brand {
  font-size: 16px;
  font-weight: 700;
  color: #fff;
}

.footer-desc {
  font-size: 13px;
  color: #94A3B8;
  line-height: 1.7;
  margin: 0 0 16px;
}

.footer-contact {
  display: flex;
  flex-direction: column;
  gap: 6px;
  font-size: 12px;
  color: #64748B;
}

.footer-heading {
  font-size: 14px;
  font-weight: 600;
  color: #fff;
  margin: 0 0 16px;
}

.footer-links {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.footer-links a {
  font-size: 13px;
  color: #94A3B8;
  cursor: pointer;
  transition: color 0.3s;
}

.footer-links a:hover {
  color: #3B82F6;
}

.qr-placeholder {
  width: 100px;
  height: 100px;
  background: rgba(255, 255, 255, 0.06);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  color: #64748B;
  margin-bottom: 12px;
}

.social-icons {
  display: flex;
  gap: 12px;
}

.social-icon {
  font-size: 20px;
  cursor: pointer;
  transition: transform 0.3s;
}

.social-icon:hover {
  transform: scale(1.15);
}

.footer-bottom {
  text-align: center;
  padding: 16px 32px;
  border-top: 1px solid rgba(255, 255, 255, 0.06);
  font-size: 12px;
  color: #64748B;
}
</style>
