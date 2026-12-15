import os
import sqlite3

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.types import Command

from workflow import graph

# 绝对路径：从哪个目录启动都读同一个 checkpoints.db（相对路径会落到 cwd）
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "checkpoints.db")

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
    print("【分析依据（代码算的）】")
    print(payload.get("analysis", ""))
    print("=" * 60)
    print("【日报草稿】")
    print(payload["draft"])
    print("=" * 60)

    # 空输入不算通过：拦住并重新询问（不把空串交给 graph）
    while True:
        answer = input("输入'通过'发布，或输入修改意见：").strip()
        if answer:
            break
        print("未收到输入，请重新输入（输入'通过'发布，或输入修改意见）")

    result = app.invoke(Command(resume=answer), config)

print("\n" + "=" * 60)
print(f"已发布：{result['output_path']}")