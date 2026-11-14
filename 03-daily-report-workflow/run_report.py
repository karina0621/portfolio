import sqlite3

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.types import Command

from workflow import graph

DB_PATH = "checkpoints.db"

conn = sqlite3.connect(DB_PATH, check_same_thread=False)
memory = SqliteSaver(conn)
app = graph.compile(checkpointer=memory)

config = {"configurable": {"thread_id": "report-2026-11-06"}}

# ↓↓↓ 这就是你缺的部分
init_state = {
    "date": "2026-11-06",
    "raw": {},
    "prev_raw": {},
    "analysis": "",
    "draft": "",
    "review_comment": "",
    "final": "",
    "output_path": "",
    "round": 0,
    "error": "",
}
# ↑↑↑

# 判断有没有未完成的流程（重启续接的关键）
snapshot = app.get_state(config)

if snapshot.next:
    print(f"发现未完成的流程（停在 {snapshot.next}），继续上次审核")
    result = app.invoke(None, config)
else:
    print("开始新流程")
    result = app.invoke(init_state, config)

while "__interrupt__" in result:
    payload = result["__interrupt__"][0].value

    print("\n" + "=" * 60)
    print(f"待审核的日报（第 {payload.get('round', 0)} 版）")
    print("=" * 60)
    print(payload["draft"])
    print("=" * 60)

    answer = input("输入'通过'发布，或输入修改意见：").strip()
    result = app.invoke(Command(resume=answer), config)

print("\n" + "=" * 60)
print(f"已发布：{result['output_path']}")