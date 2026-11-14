# AI 应用开发作品集

> Python · RAG · Agent · LangGraph

四个从零实现的 AI 应用项目，覆盖**检索增强、工具调用、工作流编排、多智能体协作**四个方向。
每个项目都有可量化的数据、明确的已知问题和设计取舍说明。

---

## 项目索引

| # | 项目 | 核心技术 | 关键数据 | 目录 |
|---|---|---|---|---|
| 1 | **课程资料问答系统** | RAG + Chroma + bge 中文向量 | 96 段、20 题评测 k=3 与 top1 双 **100%**、单次 1.2 秒 | [`01-course-rag`](01-course-rag/) |
| 2 | **客服工单助手** | ReAct + Function Calling | **6 个工具**、二次确认"拒绝后零写入" | [`02-ticket-agent`](02-ticket-agent/) |
| 3 | **自动化日报生成** | LangGraph 状态图 + 人工审核 | **5 节点**、`interrupt` 审批、重启续接 | [`03-daily-report-workflow`](03-daily-report-workflow/) |
| 4 | **多角色协作 Agent** | LangGraph 多角色流水线 | 三角色（研究/写作/审稿）、**7 分 → 9 分** | [`04-multi-agent-team`](04-multi-agent-team/) |

---

## 四个项目的定位

| | 项目一 | 项目二 | 项目三 | 项目四 |
|---|---|---|---|---|
| 类型 | RAG（查资料） | Agent（办事） | 工作流（编排） | 多 Agent（协作） |
| 核心 | 检索 + 评测 | 工具 + 护栏 | 状态机 + 人工介入 | 视角隔离 + 质量闭环 |
| 一句话 | "答案有出处" | "危险操作要确认" | "发布前必须人审" | "不同角色不同视角" |

---

## 技术栈

| 类别 | 使用 |
|---|---|
| 语言 | Python 3.12 |
| 大模型 | DeepSeek `deepseek-chat`（Function Calling、JSON 输出） |
| RAG | ChromaDB、bge-small-zh-v1.5（本地向量模型）、LangChain |
| Agent 编排 | 手写 ReAct 循环、LangGraph（状态图、条件边、interrupt） |
| 持久化 | SqliteSaver（LangGraph checkpoint） |
| 前端 | Streamlit |
| 部署 | Dockerfile（Web 项目） |

---

## 关于我

- 计算机科学与技术专业，2027 届
- 从零基础到四个 AI 应用项目落地，用时约 1 个月
- 习惯用数据验证结论：所有优化都通过自建评测集或评分对照，而非凭感觉调参

**求职意向**：AI 应用开发 / Agent 开发（实习）

---

## 说明

- 各项目详细说明见子目录 README
- 运行需要 `DEEPSEEK_API_KEY` 环境变量（各项目根目录 `.env`，**不提交**）
- 向量库与模型文件体积大，未纳入仓库，按各项目 README 的"快速开始"重建
