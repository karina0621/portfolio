# 客服工单助手（Agent）

> 基于 ReAct 循环的电商客服 Agent。能查订单、查物流、答售后政策、创建工单、转人工。
> 核心设计：**只读操作直接调，写入操作强制二次确认。**

---

## 解决什么问题

电商客服要同时操作订单系统、物流系统、售后知识库，还要手动建工单。用户一句话问三个系统，客服要切换四次窗口。

这个助手把五个能力收进一个对话入口，并且**在不可逆操作上加确认**，避免 AI 误操作。

---

## 功能

| 能力 | 工具 | 类型 |
|---|---|---|
| 查订单状态 | `query_order` | 只读 |
| 查物流进度 | `query_logistics` | 只读 |
| 查售后政策 | `search_faq` | 只读 |
| 创建工单 | `create_ticket` | **写入（需确认）** |
| 查工单列表 | `list_tickets` | 只读 |
| 转人工 | `transfer_to_human` | 动作 |

---

## 界面截图

**查询 + 多轮记忆**（"那物流呢"没有重复订单号）：

![查询与多轮对话](docs/screenshot-1.png)

**转人工 + 工单列表**（关键词触发，直接转接不查单）：

![转人工与工单列表](docs/screenshot-2.png)

**写操作二次确认**（AI 先复述订单信息，用户确认后才落库）：

![等待确认](docs/screenshot-3.png)

![创建成功](docs/screenshot-4.png)

---

## 安全设计（本项目重点）

**1. 护栏放在工具层，不依赖 Prompt**

```python
def create_ticket(order_id, issue, confirmed=False):
    if not confirmed:
        return "NEED_CONFIRM: 即将创建工单... 请先向用户确认..."
    # 真正写入
```

模型第一次调用**必然**拿到 `NEED_CONFIRM`，无法直接落库。Prompt 只是"建议"，代码才是"法律"。

**2. 确定性规则放代码层**

用户说"我要人工"，关键词检测直接转人工，不交给模型判断——**不等它查完订单再说"好的"**。

**3. 工单可追溯**

所有工单写入 `data/tickets.json`，可查询、可过滤。

---

## 技术栈

| 环节 | 选型 |
|---|---|
| 生成模型 | `deepseek-chat`（Function Calling） |
| Agent 循环 | 手写 ReAct（think → tool → observe） |
| 记忆 | 对话历史跨轮传递（`messages` 累积） |
| 前端 | Streamlit |
| 数据 | JSON 文件（订单 / FAQ / 工单） |

---

## 目录结构

```text
Day27工单Agent/
├─ agent.py              工具定义 + ReAct 循环 + 转人工检测
├─ tools.py              六个工具的实现
├─ app.py                Streamlit 页面
├─ data/
│  ├─ orders.json        订单数据（3 条）
│  ├─ faq.json           售后政策（5 条）
│  └─ tickets.json       工单记录（运行时生成）
├─ .streamlit/
│  └─ config.toml        headless 配置
└─ README.md
```

---

## 快速开始

```powershell
cd C:\Users\lgh\Desktop\dhs\ai_learning\Day27工单Agent

# 命令行版
& ..\venv\Scripts\python.exe agent.py

# 网页版（浏览器打开 http://localhost:8501）
& ..\venv\Scripts\python.exe -m streamlit run app.py
```

**试试这些**：

```
查一下订单 A123 到哪了
那物流呢？                    ← 多轮记忆
帮我给 A123 建个工单，说没收到货  ← 会先要求确认
确认
我有哪些工单
我要人工                      ← 直接转人工
```

---

## 实测数据

| 指标 | 值 |
|---|---|
| 工具数 | **6 个**（查订单/查物流/查 FAQ/建工单/查工单列表/转人工） |
| 数据规模 | 订单 3 条、FAQ 5 条 |
| 二次确认 | 不传 `confirmed` 时**必返回 NEED_CONFIRM**，无法绕过 |
| 拒绝后写入 | **零**（实测 `tickets.json` 仅含已确认的记录） |
| 多轮记忆 | 第二句"那物流呢"能正确指代第一句的订单号 |
| 转人工触发 | 关键词命中即转，**不经过模型判断** |
| 并行工具 | 支持单轮调用多个工具 |

---

## 已知问题

1. **数据是 JSON 文件**，没有并发控制。多人同时建工单会覆盖写。生产要用数据库。
2. **订单/物流是模拟数据**（`orders.json` 固定 3 条），接真实系统需要改 `tools.py`。
3. **转人工是模拟动作**（只返回一句话），没有真正接入人工客服系统。
4. **没有用户身份**：所有对话共享同一份工单记录，无法区分"我的工单"。
5. **重复检索**：模型偶尔会用不同措辞调两次 `search_faq`，多花一次调用。

---

## 这个项目回答了什么面试问题

| 面试问题 | 这个项目的答案 |
|---|---|
| Agent 和 RAG 的区别？ | RAG 查资料（只读），Agent 办事（有副作用） |
| 怎么防止 AI 误操作？ | 护栏放工具层：`create_ticket` 不传 `confirmed` 必返回 NEED_CONFIRM |
| 为什么不用 Prompt 拦？ | Prompt 是建议，模型可能跳过；代码是硬拦截 |
| 工具怎么定义才准？ | `description` 写清"做什么/输入/输出"，写操作还要写"怎么调用" |
| 模型反复调同一个工具怎么办？ | 错误信息写成指令（"请不要再调用，直接说明"），实测重试 4 次降到 1 次 |
| 什么时候转人工？ | 确定性规则放代码层（关键词），模糊判断给模型 |
| 这个项目有什么不足？ | 模拟数据、无并发控制、无用户身份、转人工是假的 |

---

## 当前进度

- [x] 六工具（查订单/物流/FAQ/建工单/列表/转人工）
- [x] 二次确认护栏（已验证"拒绝后零写入"）
- [x] 多轮记忆
- [x] 关键词触发转人工
- [x] Streamlit 页面
- [ ] 接入真实数据库
- [ ] 用户身份与工单归属
- [x] Dockerfile + requirements.txt + .dockerignore（本机未装 Docker，未构建）
