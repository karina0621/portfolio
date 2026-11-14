import json
import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(api_key=os.getenv("DEEPSEEK_API_KEY"), base_url="https://api.deepseek.com")


# ============ 模拟搜索（真实项目换成真接口）============
FAKE_SOURCES = {
    "agent": [
        "2026 年企业级 AI 应用中，Agent 类产品占比达到 34%，较去年翻倍。",
        "Gartner 预测：到 2028 年，33% 的企业软件将包含 Agent 能力。",
        "当前 Agent 落地最大的障碍是可靠性，其次是成本。",
        "多 Agent 协作在生产环境中仍是少数，主要用于研究型任务。",
    ],
}

def _search(topic: str) -> str:
    key = "agent" if "agent" in topic.lower() or "智能体" in topic else ""
    items = FAKE_SOURCES.get(key, ["暂无相关资料。"])
    return "\n".join(f"- {x}" for x in items)


# ============ 角色 1：研究员 ============
def researcher(state):
    topic = state["topic"]
    sources = _search(topic)

    prompt = f"""你是研究员。请从下面的资料中提炼关键事实。

要求：
1. 只列事实，不要加入你的观点或推测。
2. 每条一句话，最多 5 条。
3. 保留数字（有数字才算事实）。

【资料】
{sources}

【主题】{topic}
"""

    resp = client.chat.completions.create(
        model="deepseek-chat",
        messages=[{"role": "user", "content": prompt}],
        temperature=0,
    )
    research = resp.choices[0].message.content
    print(f"  [researcher] 提炼了 {research.count(chr(10)) + 1} 条事实")
    return {"research": research, "sources": sources}


# ============ 角色 2：写手 ============
def writer(state):
    comment = state.get("review_comment") or ""

    prompt = f"""你是报告写手。请基于下面的事实清单，写一份简短的研究报告。

硬性要求：
1. **不超过 300 字**（这条最重要）
2. 只能用给定事实，不许加入资料里没有的信息
3. 结构：一段概述 + 3 条要点 + 一句结论
4. 如果事实清单超过 3 条，**只选最重要的 3 条**，不要全部罗列
5. 不要写标题

【事实清单】
{state['research']}
"""

    if comment:
        prompt += f"""
【上轮审稿意见（必须改进）】
{comment}
"""

    resp = client.chat.completions.create(
        model="deepseek-chat",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
    )
    draft = resp.choices[0].message.content
    new_round = state.get("round", 0) + 1
    print(f"  [writer] 第 {new_round} 版，{len(draft)} 字")
    return {"draft": draft, "round": new_round}


# ============ 角色 3：审稿人 ============
def reviewer(state):
    prompt = f"""你是严格的审稿人。请评估下面这份报告。

评分标准（1-10）：
- 事实准确性：报告是否只用了下面的**事实清单**，有没有编造或夸大
- 结构清晰度：是否有概述、要点、结论
- 表达质量：是否简洁、无空话

只输出 JSON，格式：
{{"score": 8, "issues": ["问题1", "问题2"]}}

【事实清单（核对依据）】
{state['research']}

【待审报告】
{state['draft']}
"""
    resp = client.chat.completions.create(
        model="deepseek-chat",
        messages=[{"role": "user", "content": prompt}],
        temperature=0,
        response_format={"type": "json_object"},
    )

    try:
        data = json.loads(resp.choices[0].message.content)
        score = int(data.get("score", 0))
        issues = data.get("issues", [])
    except Exception:
        score, issues = 0, ["审稿输出解析失败"]

    scores = list(state.get("scores") or []) + [score]
    print(f"  [reviewer] 第 {state.get('round', 0)} 轮评分 {score}，问题 {len(issues)} 个")
    return {
        "score": score,
        "review_comment": "\n".join(f"- {x}" for x in issues),
        "scores": scores,
    }