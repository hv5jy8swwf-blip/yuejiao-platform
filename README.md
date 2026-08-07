# 粤教智能服务平台

粤教智能服务平台是一套面向教育机构（留学咨询与招生研判）的 AI 辅助业务系统。它将咨询对话转化为结构化客户画像，匹配产品与院校方案，并生成招生顾问可直接跟进的研判结论；同时覆盖情绪风险提示、内容安全过滤与数据问询能力。

## 技术栈

**后端**

- FastAPI + SQLAlchemy + Alembic（MySQL）
- LangChain 接入 LLM（OpenAI 兼容接口），ChromaDB 作为知识库向量存储
- SSE 流式对话、python-docx / PyPDF2 文档加载、OpenpyXL 表格处理

**前端**

- Vue 3 + TypeScript + Vite
- Element Plus、Pinia、Vue Router、Axios、ECharts

## 功能模块

- **客户画像提取**：从对话中抽取学历、意向国家、预算、意愿度等结构化字段
- **产品与院校匹配**：基于画像与产品规则的加权匹配，输出推荐结论
- **情绪分析**：对话情绪打分与风险分级
- **内容安全**：咨询内容合规过滤
- **研判报告**：按画像与对话聚合数据生成报告
- **数据问询**：自然语言转 SQL 查询业务数据

## 快速开始

**后端**

```bash
cd backend
pip install -r requirements.txt
# 在 .env 中配置 MySQL 连接与大模型接口
uvicorn main:app --reload
```

**前端**

```bash
cd frontend
npm install
npm run dev
```

## 说明

- 代码里的 `admin@yuejiao.com` 等为本地示例账号，接入生产环境前请替换。
- 数据处理与大模型调用按业务合规要求使用，演示数据仅用于本地验证。