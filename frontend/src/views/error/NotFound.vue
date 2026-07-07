<template>
  <div class="not-found">
    <div class="not-found-content">
      <div class="not-found-icon">
        <svg viewBox="0 0 200 120" width="200" height="120">
          <defs>
            <linearGradient id="nf-grad" x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" stop-color="#1E40AF" />
              <stop offset="100%" stop-color="#D97706" />
            </linearGradient>
          </defs>
          <text x="100" y="80" text-anchor="middle" fill="url(#nf-grad)" font-size="72" font-weight="bold">404</text>
          <line x1="40" y1="100" x2="160" y2="100" stroke="#e2e8f0" stroke-width="1" />
        </svg>
      </div>
      <h2 class="not-found-title">页面未找到</h2>
      <p class="not-found-desc">抱歉，您访问的页面不存在或已被移除。</p>
      <div class="not-found-actions">
        <el-button type="primary" @click="$router.push('/')">返回首页</el-button>
        <el-button @click="$router.back()">返回上一页</el-button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.not-found {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 100vh;
  background: var(--bg-dark, #f0f2f5);
  padding: 24px;
}

.not-found-content {
  text-align: center;
  max-width: 480px;
  animation: fade-in-up 0.5s ease-out;
}

.not-found-icon {
  margin-bottom: 24px;
}

.not-found-title {
  font-size: 28px;
  font-weight: 700;
  color: var(--text-primary, #1e293b);
  margin: 0 0 12px;
}

.not-found-desc {
  font-size: 16px;
  color: var(--text-muted, #94a3b8);
  margin: 0 0 32px;
  line-height: 1.6;
}

.not-found-actions {
  display: flex;
  gap: 12px;
  justify-content: center;
}
</style>
