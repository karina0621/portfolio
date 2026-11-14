import json
import os
import time
from typing import TypedDict
from langgraph.graph import END,START,StateGraph
from langgraph.types import interrupt

from dotenv import load_dotenv
from openai import OpenAI

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")

load_dotenv()
client = OpenAI(api_key=os.getenv("DEEPSEEK_API_KEY"), base_url="https://api.deepseek.com")


class State(TypedDict):
    date: str          # 要生成哪天的日报
    raw: dict          # 原始数据
    prev_raw: dict     # 前一天数据（算环比）
    analysis: str      # 分析结论（纯代码算出来的）
    draft: str         # LLM 写的草稿
    review_comment: str  # 人工意见（空 = 通过）
    final: str         # 最终稿
    output_path: str   # 发布到哪
    round: int            # 新增：审到第几版
    error: str       # 空 = 正常；非空 = 有降级

def timed(name):
    def decorator(fn):
        def wrapper(state):
            start = time.time()
            result = fn(state)
            cost = time.time() - start
            print(f"  [timer] {name} 耗时 {cost:.2f}s")
            return result
        return wrapper
    return decorator

@timed("fetch_data")
def fetch_data(state: State):
    """读当天 + 前一天的数据"""
    date = state["date"]
    path = os.path.join(DATA_DIR, f"sales_{date}.json")

    if not os.path.exists(path):
        print(f"  [fetch_data] ⚠️ 没有 {date} 的数据，降级为'无数据报告'")
        return {
            "raw": {},
            "prev_raw": {},
            "analysis": f"日期：{date}\n数据缺失：未找到当天销售数据，请检查数据同步。",
            "error": f"数据文件不存在：sales_{date}.json",
        }
    
    with open(path, "r", encoding="utf-8") as f:
        raw = json.load(f)

    # 找前一天（这里简化：写死 11-05，真实项目用 datetime 减一天）
    prev_path = os.path.join(DATA_DIR, "sales_2026-11-05.json")
    prev_raw = {}
    if date != "2026-11-05" and os.path.exists(prev_path):
        with open(prev_path, "r", encoding="utf-8") as f:
            prev_raw = json.load(f)

    print(f"  [fetch_data] 读到 {date}：{raw['total_orders']} 单，{raw['total_revenue']} 元")
    return {"raw": raw, "prev_raw": prev_raw,"error":""}

@timed("analyze")
def analyze(state: State):
    """纯代码计算，不调 LLM —— 数字必须准"""
    # 上游已经降级（没数据），直接跳过，保留 fetch 写好的 analysis
    if state.get("error") or not state.get("raw"):
        print("  [analyze] 上游数据缺失，跳过分析")
        return {}

    raw = state["raw"]
    prev = state.get("prev_raw") or {}

    lines = [f"日期：{raw['date']}"]
    lines.append(f"订单数：{raw['total_orders']}，销售额：{raw['total_revenue']:.2f} 元")

    if prev:
        order_diff = raw["total_orders"] - prev["total_orders"]
        rev_diff = raw["total_revenue"] - prev["total_revenue"]
        order_pct = order_diff / prev["total_orders"] * 100
        rev_pct = rev_diff / prev["total_revenue"] * 100
        lines.append(
            f"环比：订单 {order_diff:+d}（{order_pct:+.1f}%），"
            f"销售额 {rev_diff:+.2f}（{rev_pct:+.1f}%）"
        )
    else:
        lines.append("环比：无前一天数据")

    # Top 商品
    top = sorted(raw["top_products"], key=lambda x: x["revenue"], reverse=True)[:3]
    lines.append("Top 商品（按销售额）：")
    for i, p in enumerate(top, 1):
        lines.append(f"  {i}. {p['name']}：{p['qty']} 件，{p['revenue']} 元")

    # 渠道占比
    total = sum(raw["channels"].values())
    lines.append("渠道占比：")
    for name, cnt in raw["channels"].items():
        lines.append(f"  {name}：{cnt} 单（{cnt / total * 100:.1f}%）")

    analysis = "\n".join(lines)
    print("  [analyze] 分析完成")
    return {"analysis": analysis}

@timed("write_draft")
def write_draft(state: State):
    """让 LLM 根据分析结果写日报草稿"""
    comment = state.get("review_comment") or ""

    prompt = f"""你是电商运营助理。请根据下面的数据，写一份简洁的工作日报。

要求：
1. 开头一句话总结整体表现（涨还是跌）。
2. 中间列 2-3 条关键发现（用数据说话）。
3. 结尾给 1 条具体建议。
4. 全文不超过 200 字，用 Markdown 格式。
5.不要输出标题，文件名已有，直接从'整体表现'开始。

【数据】
{state['analysis']}
"""

    if comment:
        prompt += f"""
【上一版的人工修改意见】
{comment}

请根据意见重写，只输出修改后的日报正文。
"""

    resp = client.chat.completions.create(
        model="deepseek-chat",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
    )
    draft = resp.choices[0].message.content
    new_round = state.get("round", 0) + 1
    print(f"  [write_draft] 草稿已生成（第 {new_round} 版）")
    return {"draft": draft, "round": new_round}

def human_review(state: State):
    answer = interrupt({
        "action": "review_draft",
        "round": state["round"],
        "draft": state["draft"],
        "question": "输入'通过'发布，或输入修改意见",
    })

    if answer.strip() == "通过":
        return {"final": state["draft"], "review_comment": ""}

    return {"review_comment": answer}

def publish(state: State):
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    path = os.path.join(OUTPUT_DIR, f"{state['date']}_日报.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"# {state['date']} 工作日报\n\n")
        if state.get("error"):
            f.write(f"> ⚠️ 数据异常：{state['error']}\n\n")
        f.write(state["final"])

    print(f"  [publish] 已写入 {path}")
    return {"output_path": path}

def route_after_review(state: State):
    if state["review_comment"]:
        return "write"
    return "publish"


graph = StateGraph(State)
graph.add_node("fetch", fetch_data)
graph.add_node("analyze", analyze)
graph.add_node("write", write_draft)
graph.add_node("review", human_review)
graph.add_node("publish", publish)

graph.add_edge(START, "fetch")
graph.add_edge("fetch", "analyze")
graph.add_edge("analyze", "write")
graph.add_edge("write", "review")
graph.add_conditional_edges(
    "review",
    route_after_review,
    {"write": "write", "publish": "publish"},
)
graph.add_edge("publish", END)

# 注意：这里只定义图，不编译、不运行。
# 运行入口是 run_report.py（它负责 compile + checkpointer + 人工审核交互）
