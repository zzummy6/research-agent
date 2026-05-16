# 行业研报生成 Agent

基于多智能体协作的自动化行业研报生成系统（Research Report Generation Agent）。

## 架构概述

系统采用 6 个专业化 AI Agent 协同工作，通过 RAG（检索增强生成）管道自动生成专业行业研究报告：

```
用户输入话题 → PlannerAgent 规划大纲 → SearchAgent 搜索资料
→ RetrievalAgent 抓取+向量化 → AnalystAgent 分析证据
→ WriterAgent 撰写报告 → ReviewerAgent 质量审查 → 输出报告
```

### RAG 管道
- **嵌入模型**: sentence-transformers/all-MiniLM-L6-v2
- **向量存储**: FAISS (IndexFlatL2)
- **LLM**: DeepSeek Chat API

### 6 个 Agent
| Agent | 角色 | 职责 |
|---|---|---|
| PlannerAgent | 研究规划专家 | 根据话题生成章节大纲和搜索策略 |
| SearchAgent | 信息检索专家 | 按关键词执行网络搜索 |
| RetrievalAgent | 检索与向量存储专家 | 抓取网页、分块、向量化、向量检索 |
| AnalystAgent | 行业分析专家 | 分析证据，提取关键洞察 |
| WriterAgent | 报告撰写专家 | 撰写专业行业研究报告章节 |
| ReviewerAgent | 质量审查专家 | 审查报告质量、准确性、完整性 |

## 技术栈

### 后端
- **框架**: FastAPI (Python)
- **数据库**: SQLite (aiosqlite)
- **向量存储**: FAISS
- **嵌入模型**: sentence-transformers
- **LLM**: DeepSeek API
- **实时推送**: Server-Sent Events (SSE)

### 前端
- **框架**: Vue 3 + TypeScript + Vite
- **UI 库**: Element Plus
- **状态管理**: Pinia
- **图表**: ECharts
- **Markdown**: marked

## 快速开始

### 环境要求
- Python 3.9+
- Node.js 18+
- DeepSeek API Key ([获取地址](https://platform.deepseek.com/api_keys))

### 1. 配置环境变量

```bash
cp .env.example .env
```

编辑 `.env`，填入你的 DeepSeek API Key：

```env
DEEPSEEK_API_KEY=sk-your-key-here
```

### 2. 启动后端

```bash
cd backend
pip install -r requirements.txt
python run.py
```

后端运行在 http://localhost:8000

### 3. 启动前端

```bash
cd frontend
npm install
npm run dev
```

前端运行在 http://localhost:3000，开发模式下自动代理 API 请求到后端。

## API 端点

| 方法 | 路径 | 说明 |
|---|---|---|
| POST | `/api/research/start` | 启动研究任务 |
| GET | `/api/research/{task_id}` | 获取任务状态 |
| GET | `/api/research/{task_id}/stream` | SSE 实时进度流 |
| GET | `/api/research/{task_id}/sections` | 获取章节内容 |
| POST | `/api/research/{task_id}/rerun-section` | 重新生成章节 |
| GET | `/api/research/{task_id}/sources` | 获取信息来源 |
| GET | `/api/research/{task_id}/export` | 导出报告 |

## 项目结构

```
agent/
├── backend/
│   ├── app/
│   │   ├── agents/          # 6 个 AI Agent
│   │   ├── tools/           # 向量存储、网页抓取、检索等工具
│   │   ├── services/        # ResearchWorkflow 编排引擎
│   │   ├── routers/         # API 路由
│   │   ├── models/          # 数据库模型
│   │   └── config.py        # 配置
│   ├── data/                # 运行时数据（SQLite, FAISS 索引）
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── views/           # 页面组件
│   │   ├── components/      # 通用组件
│   │   ├── stores/          # Pinia 状态
│   │   ├── api/             # API 请求层
│   │   └── router/          # 路由配置
│   └── package.json
├── .env.example             # 环境变量模板
└── .gitignore
```

## License

MIT
