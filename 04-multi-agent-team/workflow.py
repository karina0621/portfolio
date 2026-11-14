from typing import TypedDict

from langgraph.graph import END, START, StateGraph

from roles import researcher, reviewer, writer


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


def route_after_review(state: State):
    """分数够 或 已改 2 轮 → 定稿；否则退回改写"""
    if state["score"] >= 8 or state.get("round", 0) >= 2:
        print(f"  [route] 定稿（分数 {state['score']}，第 {state.get('round')} 轮）")
        return "finalize"
    print(f"  [route] 退回改写（分数 {state['score']} < 8）")
    return "writer"


def finalize(state: State):
    print(f"  [finalize] 定稿，分数历史 {state['scores']}")
    return {"final": state["draft"]}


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
    }
    result = app.invoke(init, {"recursion_limit": 20})

    print("\n" + "=" * 60)
    print("分数历史：", result["scores"])
    print("=" * 60)
    print("最终稿：")
    print(result["final"])