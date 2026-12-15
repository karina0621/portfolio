# 课程资料问答系统（Course RAG）

> 把多门课的笔记放进一个入口，用自然语言提问，答案带来源引用。
> 基于 RAG（检索增强生成）：先从资料里检索相关片段，再让大模型基于片段回答。

---

## 解决什么问题

期末复习时，Python、数据库、计算机网络、操作系统几门课的资料散在不同文件里。想查一个知识点（比如"B+ 树为什么适合做索引"），得逐个文件搜索、翻页、定位，大量时间花在"找资料"而不是"理解"上。

这个工具把 5 份课程资料建成索引，直接提问：

```
你：B+ 树为什么比二叉树适合做索引？
系统：B+ 树一个节点能存多个键，树高更低，磁盘 I/O 次数更少 [1]。
      来源：数据库笔记.md / 面试高频八股.md
```

**核心原则**：资料里没有的，必须回答"根据现有资料无法回答"，不靠大模型自己编。

---

## 功能

- 支持 `.md` / `.txt` 文档，一次建索引
- 自然语言问答，答案带 `[1][2]` 引用编号和来源文件名
- 检索不到相关片段时直接返回"无法回答"，不浪费 API 调用
- 内置 20 题评测集，量化检索质量（k=3 命中率、top1 命中率）

---

## 技术栈

系统里有**两个模型**，职责完全不同：

| 类型 | 模型 | 职责 | 运行位置 |
|---|---|---|---|
| 向量模型（Embedding） | `bge-small-zh-v1.5` | 把文字变成向量，负责**找资料** | 本地 CPU，95MB |
| 生成模型（LLM） | `deepseek-chat` | 读资料、写答案，负责**说人话** | 云端 API |

| 环节 | 选型 |
|---|---|
| 文档加载 | LangChain `TextLoader` |
| 文本切分 | `RecursiveCharacterTextSplitter` |
| 向量化 | `bge-small-zh-v1.5` |
| 向量存储 | ChromaDB（嵌入式） |
| 大模型调用 | `openai` SDK（DeepSeek 兼容 OpenAI 接口） |
| 前端 | Streamlit（`app.py`，`cache_resource` 缓存模型） |
| 部署 | Dockerfile（本机未装 Docker，未实际构建） |

---

## 工作流程

```text
data/raw/*.md
   │  加载（TextLoader，统一 source）
   ▼
Document 列表
   │  切分（chunk_size=350, overlap=50）
   ▼
chunks
   │  向量化（bge-small-zh-v1.5）
   ▼
Chroma 向量库
   │  检索（top-k + 距离阈值）
   ▼
相关片段
   │  拼 Prompt（编号 + 来源 + "没有就说不知道"）
   ▼
deepseek-chat
   ▼
答案 + [1][2] 引用
```

---

## 目录结构

```text
01-course-rag/
├─ core/                 能力层（可被其他项目复用）
│  ├─ __init__.py
│  ├─ config.py          路径与参数集中管理
│  ├─ loader.py          多格式文档加载
│  └─ qa.py              检索 + 阈值拒答 + 引用回答
├─ scripts/              入口层（跑一次就结束）
│  ├─ check_loader.py    加载自检
│  ├─ build_index.py     建索引
│  ├─ ask.py             命令行问答
│  └─ evaluate.py        跑评测集
├─ data/
│  ├─ raw/               5 份原始文档
│  └─ index/             向量库（不进 Git，构建生成）
├─ models/               本地向量模型（不进 Git，按 README 下载）
├─ eval/                 评测集
├─ docs/                 界面截图
├─ app.py                Streamlit 页面
├─ Dockerfile
├─ PRD.md                需求文档
├─ requirements.txt
└─ README.md
```

---

## 快速开始

> 以下命令在 `01-course-rag/` 目录下执行（PowerShell）。

```powershell
# 1. 创建虚拟环境并安装依赖
python -m venv venv
.\venv\Scripts\python -m pip install -r requirements.txt

# 2. 下载中文向量模型（约 95MB）到 models/bge-small-zh-v1.5
.\venv\Scripts\python -m pip install huggingface_hub
.\venv\Scripts\huggingface-cli download BAAI/bge-small-zh-v1.5 --local-dir models/bge-small-zh-v1.5
# 已有模型的话，也可以不下载，设环境变量指向它：
# $env:BGE_MODEL_PATH = "D:\your\path\bge-small-zh-v1.5"

# 3. 配置 API Key：在项目根建 .env，内容一行：
#    DEEPSEEK_API_KEY=你的key
# （.env 已在 .gitignore 中，不会被提交）

# 4. 检查文档能否正确加载
.\venv\Scripts\python scripts\check_loader.py

# 5. 建索引（预期输出：切成 96 段 → 入库 96 条）
.\venv\Scripts\python scripts\build_index.py

# 6. 命令行提问
.\venv\Scripts\python scripts\ask.py

# 7. 网页版（浏览器打开 http://localhost:8501）
.\venv\Scripts\python -m streamlit run app.py

# 8. 跑评测
.\venv\Scripts\python scripts\evaluate.py
```

> 网页版配置在 `.streamlit/config.toml`，已设为 headless，避免首次运行要求输入邮箱。
> `data/index/` 和 `models/` 体积大，不进 Git，按上面步骤重建。

---

## 评测

| 指标 | 目标 | 实际 |
|---|---|---|
| 评测集规模 | 20 题 | **20 题**（5 份文档各 4 题） |
| k=3 命中率 | ≥ 95% | **100%**（20/20） |
| top1 命中率 | ≥ 90% | **100%**（20/20） |
| 单次响应 | ≤ 5 秒 | **1.2 秒**（预热后 3 次平均；首次加载模型约 10 秒） |
| 拒答（手测） | — | 超纲问题手测全部拒答；**无负例集脚本，未统计拒答率** |

> 对照组：在 10 题小规模评测中，`bge-small-zh-v1.5` 的 top1 命中率为 100%，
> 相同条件下英文模型 `all-MiniLM-L6-v2` 只有 40%。

**测量方法**：`scripts/evaluate.py` 读取 `eval/cases.json`，对每题检索 top3；
若 **top1 距离 ≥ 阈值 1.1** 则整体拒答（与 `core/qa.py` 的拒答逻辑一致），否则取过阈值的片段，
判断期望来源是否在结果中（k=3）以及是否排第一（top1）。

> ⚠️ 这是**文件级**评测：判的是"排第一的片段来自期望文件"，不是"答案所在的那一段被召回"。
> 它能排除"答案跨文件、无法判分"的题（初版 2 题已替换），但排除不了"同文件里排错了段"。
> 段级评测（给每个 chunk 标 ID、评测集标到段）是 v2 要补的。

---

## 当前进度

- [x] 需求文档（PRD）
- [x] 项目骨架与配置
- [x] 多格式文档加载（md / txt）
- [x] 建索引（**96 段**）
- [x] 问答 + 来源引用（阈值 1.1）
- [x] 20 题评测集（k=3 与 top1 均 **100%**）
- [x] Streamlit 页面
- [x] Dockerfile（本机未安装 Docker，未实际构建）
- [x] 界面截图（`docs/`，2 张）

---

## 已知问题

1. **评测集迭代记录**：初版 20 题中有 2 题答案跨文档（"索引失效"在数据库笔记和面试八股里都有，"嵌套字典修改"在 Python 基础和八股里都有），top1 只有 90%。把这两题替换为唯一答案题（"聚簇索引和非聚簇索引的区别""深拷贝和浅拷贝的区别"）后，top1 达到 100%。**这不是刷分，是修正标注错误**——原题无法判定系统对错。
2. **术语差异**：用户写"硬连接"（错别字），文档写"硬链接"，排序会出错。当前靠规范问法规避，未做同义词映射或查询改写。
3. **表格类内容检索弱**：纯表格段落语义稀疏，正确段落曾排到第 10 位（距离 1.0024）。在表格旁补一句自然语言总结后降到 0.6x，排回第一。这说明**文档要按"可检索"的方式写**，而不只是给人读。
4. **单机单用户**：没有鉴权、没有并发控制，`session` 只存在内存里，重启即丢。
5. **评测是文件级的**：判定"排第一的片段来自期望文件"，不是"答案段被召回"；同文件里排错段也会算命中。更严谨要做段级标注（v2）。
6. **评测集 20 题偏小**：20 题全对按 rule of three 统计下界约 85%，"100%"只代表这套题上没暴露问题，不代表泛化。
7. **没有负例集**：拒答目前靠手测超纲问题，没有写成脚本统计"拒答率/误拒率"。

---

## 设计取舍

**为什么用 `bge-small-zh-v1.5` 而不是 `all-MiniLM-L6-v2`**

英文模型处理中文时区分度不足：早期测试中，"超纲问题"的检索距离（0.4315）比"正确答案"（0.4473）还小，导致阈值失效。换成中文模型后，同一套评测的 top1 命中率从 40% 提升到 100%。

**为什么 `chunk_size=350`**

资料多为 2000-11000 字的中文笔记，350 字能容纳一个完整知识点（如一个面试问答），同时避免单段过长稀释检索精度。`overlap=50` 保证跨段句子不被切断。

**为什么用 Chroma 而不是 FAISS**

Chroma 自带持久化和 metadata 过滤，不需要自己维护 id 映射；项目规模小，不需要 Milvus 这类独立服务。

**为什么 v1 不做多轮对话**

先把"单轮检索准确"做扎实。多轮涉及指代消解和上下文压缩，会显著增加复杂度，放到 v2。

---

## 界面截图

> 旧版“带引用回答”截图（`[1][3]` 但来源未编号）已撤下，待用新代码重新截图。

**超纲拒答**（不相关直接返回"无法回答"，不调用大模型）：

![拒答](docs/screenshot-2.png)

