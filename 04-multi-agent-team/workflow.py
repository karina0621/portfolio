from typing import TypedDict
import os

from langgraph.graph import END, START, StateGraph

from roles import researcher, reviewer, writer

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(BASE_DIR, "output")


class State(TypedDict):
    topic: str
    sources: str
    research: str
    draft: str
    score: int
    review_comment: str
    round: int
    scores: list[int]     # 每轮分数
    final: str
    passed: bool          # 是否达到 8 分门控（未达标会显式标记）
    final_score: int


def route_after_review(state: State):
    """分数够 或 已改 2 轮 → 定稿；否则退回改写"""
    if state["score"] >= 8 or state.get("round", 0) >= 2:
        print(f"  [route] 定稿（分数 {state['score']}，第 {state.get('round')} 轮）")
        return "finalize"
    print(f"  [route] 退回改写（分数 {state['score']} < 8）")
    return "writer"


def finalize(state: State):
    passed = state["score"] >= 8
    print(f"  [finalize] 定稿，分数历史 {state['scores']}，passed={passed}")
    if not passed:
        print("  [finalize] ⚠️ 未达 8 分门控（已到轮数上限），产物标记为未达标")
    return {"final": state["draft"], "passed": passed, "final_score": state["score"]}


graph = StateGraph(State)
graph.add_node("researcher", researcher)
graph.add_node("writer", writer)
graph.add_node("reviewer", reviewer)
graph.add_node("finalize", finalize)

graph.add_edge(START, "researcher")
graph.add_edge("researcher", "writer")
graph.add_edge("writer", "reviewer")
graph.add_conditional_edges(
    "reviewer",
    route_after_review,
    {"writer": "writer", "finalize": "finalize"},
)
graph.add_edge("finalize", END)

app = graph.compile()


if __name__ == "__main__":
    init = {
        "topic": "2026 年 AI Agent 的发展趋势",
        "sources": "", "research": "", "draft": "",
        "score": 0, "review_comment": "", "round": 0, "scores": [], "final": "",
        "passed": False, "final_score": 0,
    }
    result = app.invoke(init, {"recursion_limit": 20})

    print("\n" + "=" * 60)
    print("分数历史：", result["scores"])
    print(f"最终分数：{result['final_score']}，达标：{result['passed']}")
    print("=" * 60)
    print("最终稿：")
    print(result["final"])

    # 产物落盘 + 标注事实来源与达标状态
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    path = os.path.join(OUTPUT_DIR, "report.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"# 研究报告（{result['topic']}）\n\n")
        f.write("> 事实来源：模拟数据集（FAKE_SOURCES，非真实检索，不可用于事实核查）\n")
        f.write(f"> 审稿分数：{result['final_score']}，达标：{'是' if result['passed'] else '否（未达 8 分门控）'}\n\n")
        f.write(result["final"])
    print(f"\n已落盘：{path}")