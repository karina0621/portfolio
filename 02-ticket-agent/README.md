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

**1. 写操作：服务端 pending 状态机（确认权在代码手里）**

```python
PENDING = {}   # 服务端状态：pending_id -> {payload, status: WAIT_CONFIRM / CONFIRMED}

def create_ticket(order_id, issue, pending_id=None):
    if pending_id is None:                  # 第一次：只登记，不落库
        pid = uuid4().hex[:8]
        PENDING[pid] = {"payload": {"order_id": order_id, "issue": issue},
                        "status": "WAIT_CONFIRM"}
        return f"NEED_CONFIRM: ... pending_id={pid}"
    p = PENDING.get(pending_id)
    if not p or p["status"] != "CONFIRMED":  # 状态只能由代码置 CONFIRMED
        return "ERROR: 尚未确认，不能写入。"
    if p["payload"] != {"order_id": order_id, "issue": issue}:   # 防"确认 A 写 B"
        return "ERROR: 参数与确认内容不一致，请重新确认。"
    ...真正写入...
    PENDING.pop(pending_id)                  # 执行后删除 → 幂等
```

**关键点**：`status` 从 `WAIT_CONFIRM` 改成 `CONFIRMED`，是 `run_agent` 检测到用户**整句确认**时**代码**调 `mark_confirmed(pending_id)` 改的——**模型无法调用这个函数**。

确认文本的判定（`tools.is_confirm`）：
- 先排除否定句（"不同意""不确认""先别建"）；
- 只认**整句**肯定（如 `确认`、`同意`、`是的`、`可以`），日常问句（"可以帮我查一下物流吗"）不触发；
- 一次只确认**最近一个**待确认的 pending；`mark_confirmed()` 必须传 `pending_id`，不带 id 不再批量确认。

> 历史：早期版本用的是工具参数 `confirmed=True`，但那个参数是模型自己传的，模型第一次就能传 `true`，等于把钥匙交给被锁的人——所以改成了服务端 pending 状态；上一版又用关键词子串匹配来触发确认（"不同意"含"同意"会误触发），现在已改为**整句 + 否定词拦截 + 只确认最近一个 pending**。

**2. 工具参数与异常兜底**

`agent.py` 里 `json.loads(call.function.arguments)` 和 `func(**args)` 都包了 try/except：模型输出非法 JSON 或多余参数时返回 `ERROR: ...` 给模型，**不中断会话**。

**3. 确定性规则放代码层**

用户说"我要人工"，关键词检测直接转人工，不交给模型判断。

**4. 工单可追溯**

所有工单写入 `data/tickets.json`，可查询、可过滤。

**已知局限**（诚实说明）：无用户身份（`user` 字段未校验）、JSON 无并发锁、`ticket_id` 用 `len+1`；待确认状态存内存，重启丢失。生产需改为 DB + 服务端授权 + 会话 user_id。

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
02-ticket-agent/
├─ agent.py              工具定义 + ReAct 循环 + 转人工检测
├─ tools.py              六个工具的实现 + 确认判定
├─ test_state_machine.py 状态机/确认判定测试（标准库，不调大模型）
├─ app.py                Streamlit 页面
├─ data/
│  ├─ orders.json        订单数据（3 条）
│  ├─ faq.json           售后政策（5 条）
│  └─ tickets.json       工单记录（运行时生成）
├─ .streamlit/
│  └─ config.toml        headless 配置
├─ requirements.txt
└─ README.md
```

---

## 快速开始

> 以下命令在 `02-ticket-agent/` 目录下执行（PowerShell）。需要 Python 3.10+。

```powershell
# 1. 创建虚拟环境并安装依赖
python -m venv venv
.\venv\Scripts\python -m pip install -r requirements.txt

# 2. 配置 API Key：在项目根建 .env，内容一行：
#    DEEPSEEK_API_KEY=你的key
# （.env 已在 .gitignore 中，不会被提交）

# 3. 命令行版
.\venv\Scripts\python agent.py

# 4. 网页版（浏览器打开 http://localhost:8501）
.\venv\Scripts\python -m streamlit run app.py

# 5. 跑状态机测试（不调大模型，不需要 API Key）
.\venv\Scripts\python test_state_machine.py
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
| 二次确认 | 第一次调用只登记（NEED_CONFIRM + pending_id），**不落库** |
| 用户确认 | 由代码 `mark_confirmed()` 把状态置 CONFIRMED，**模型无法调用** |
| 参数不一致 | 返回 ERROR（防"确认 A 单、写入 B 单"） |
| 幂等 | 同一个 pending_id 只能执行一次，执行后删除 |
| 多轮记忆 | 第二句"那物流呢"能正确指代第一句的订单号 |
| 转人工触发 | 关键词命中即转，**不经过模型判断** |
| 并行工具 | 支持单轮调用多个工具 |

**状态机测试**：[`test_state_machine.py`](test_state_machine.py)，10 个用例（纯标准库、不调大模型、不需要 API Key）：

- 原 5 条：第一次只登记不落库 → 未确认第二次调用报错 → 确认后参数不一致报错 → 确认后参数一致成功 → 同一 pending_id 重放报错
- 新增 5 条：否定句不确认（"不同意/不确认/先别建"）、日常问句不确认（"可以帮我查一下物流吗/好像还没到"）、整句肯定才确认、多笔 pending 只确认最近一个、`mark_confirmed()` 不带 id 拒绝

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
| 怎么防止 AI 误操作？ | 写操作走**服务端 pending 状态机**：第一次只登记不落库；用户确认由代码置状态；第二次校验 pending_id + 参数快照一致才写入 |
| 为什么不用 Prompt 拦？ | Prompt 是建议，模型可能跳过；**确认权只能由代码持有**（早期用 `confirmed` 参数，但那是模型填的，已改掉） |
| 工具怎么定义才准？ | `description` 写清"做什么/输入/输出"，写操作还要写"怎么调用" |
| 模型反复调同一个工具怎么办？ | 系统提示词要求"工具返回 ERROR 后不要反复重试，直接说明原因"（未做批量评测，实际效果因模型而异） |
| 什么时候转人工？ | 确定性规则放代码层（关键词），模糊判断给模型 |
| 这个项目有什么不足？ | 模拟数据、无并发控制、无用户身份、转人工是假的 |

---

## 当前进度

- [x] 六工具（查订单/物流/FAQ/建工单/列表/转人工）
- [x] 二次确认（服务端 pending 状态机 + 整句确认判定；`test_state_machine.py` 10 个用例通过）
- [x] 多轮记忆
- [x] 关键词触发转人工
- [x] Streamlit 页面
- [ ] 接入真实数据库
- [ ] 用户身份与工单归属
- [x] Dockerfile + requirements.txt + .dockerignore（本机未装 Docker，未构建）
