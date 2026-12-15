import json
import os

from dotenv import load_dotenv
from openai import OpenAI

from tools import (
    query_order, query_logistics, search_faq, create_ticket, transfer_to_human, list_tickets,
    mark_confirmed,
)

load_dotenv()
client = OpenAI(api_key=os.getenv("DEEPSEEK_API_KEY"), base_url="https://api.deepseek.com")

TOOLS = [
    {"type": "function", "function": {
        "name": "query_order",
        "description": "根据订单号查询订单状态，包括商品名、金额、当前状态",
        "parameters": {"type": "object", "properties": {
            "order_id": {"type": "string", "description": "订单号，如 A123"}
        }, "required": ["order_id"]},
    }},
    {"type": "function", "function": {
        "name": "query_logistics",
        "description": "根据订单号查询物流进度",
        "parameters": {"type": "object", "properties": {
            "order_id": {"type": "string", "description": "订单号"}
        }, "required": ["order_id"]},
    }},
    {"type": "function", "function": {
        "name": "search_faq",
        "description": "在客服知识库中检索退换货、发票、退款等政策说明",
        "parameters": {"type": "object", "properties": {
            "keyword": {"type": "string", "description": "关键词，如 退货、发票"}
        }, "required": ["keyword"]},
    }},
    {"type": "function", "function": {
        "name": "create_ticket",
        "description": "为用户创建售后工单。这是写操作，两段式：第一次调用（不传 pending_id）只登记待确认内容，返回 NEED_CONFIRM 和 pending_id；向用户转述并确认，用户明确同意后，再带同一个 pending_id 和相同参数调用第二次才真正写入",
        "parameters": {"type": "object", "properties": {
            "order_id": {"type": "string", "description": "订单号"},
            "issue": {"type": "string", "description": "问题描述"},
            "pending_id": {"type": "string", "description": "第一次调用返回的 pending_id；确认后第二次调用传入"},
        }, "required": ["order_id", "issue"]},
    }},
    {"type": "function", "function": {
        "name": "transfer_to_human",
        "description": "无法处理或用户要求时，转接人工客服",
        "parameters": {"type": "object", "properties": {
            "reason": {"type": "string", "description": "转人工原因"}
        }, "required": ["reason"]},
    }},
    {"type": "function", "function": {
    "name": "list_tickets",
    "description": "查询工单列表，可按订单号过滤。用户问'我的工单'时使用",
    "parameters": {"type": "object", "properties": {
        "order_id": {"type": "string", "description": "订单号，可不传（查全部）"}
    }, "required": []},
}},
]

TOOL_MAP = {
    "query_order": query_order,
    "query_logistics": query_logistics,
    "search_faq": search_faq,
    "create_ticket": create_ticket,
    "transfer_to_human": transfer_to_human,
    "list_tickets": list_tickets,
}

SYSTEM_PROMPT = """你是电商客服助手。规则：
1. 回答订单/物流/售后问题前，必须先调用对应工具查询，不要凭记忆编造。
2. 创建工单是写操作，两段式：第一次调用（不传 pending_id）只登记、返回 NEED_CONFIRM 和 pending_id；
   你必须把内容转述给用户并询问是否确认；用户明确同意后，再带同一个 pending_id 和相同参数调用 create_ticket 第二次。
3. 用户拒绝确认，就不要创建工单。
4. 查不到信息时，如实说明，或建议转人工。
5. 工具返回 ERROR 或失败时，不要反复重试，直接说明原因。
6. 如果连续 2 次查询都找不到信息，主动建议转人工，不要继续猜测。"""

HUMAN_KEYWORDS = ["人工", "投诉", "找客服", "经理", "什么破"]

# 用户明确表示同意/确认的词（代码据此把 pending 状态置为 CONFIRMED）
CONFIRM_WORDS = ["确认", "是的", "同意", "可以", "没问题", "好"]

def should_transfer(question):
    return any(k in question for k in HUMAN_KEYWORDS)


def create_history():
    return [{"role": "system", "content": SYSTEM_PROMPT}]


def run_agent(question, history, max_steps=8):
    # 用户确认动作 → 代码把 pending 状态置为 CONFIRMED（不是模型决定的）
    if any(k in question for k in CONFIRM_WORDS) and mark_confirmed():
        print("  [confirm] 用户确认已记录（服务端状态：CONFIRMED）")

    if should_transfer(question):
        history.append({"role":"user","content":question})
        answer=transfer_to_human("用户主动要求或表达不满")
        history.append({"role":"assistant","content":answer})
        return answer
    history.append({"role": "user", "content": question})

    for step in range(1, max_steps + 1):
        resp = client.chat.completions.create(
            model="deepseek-chat",
            messages=history,
            tools=TOOLS,
            tool_choice="auto",
        )
        msg = resp.choices[0].message

        if not msg.tool_calls:
            history.append({"role": "assistant", "content": msg.content})
            return msg.content

        history.append(msg)
        for call in msg.tool_calls:
            name = call.function.name
            func = TOOL_MAP.get(name)

            # 模型返回的参数是外部文本 → 解析失败不能崩，要回给模型让它重出
            try:
                args = json.loads(call.function.arguments)
            except Exception as e:
                result = f"ERROR: 参数不是合法 JSON（{e}），请重新输出。"
                print(f"  [{step}] {name} 参数解析失败")
                print(f"       -> {result}")
                history.append({"role": "tool", "tool_call_id": call.id, "content": str(result)})
                continue

            if func is None:
                result = f"ERROR: 工具 {name} 不存在"
            else:
                try:
                    result = func(**args)
                except Exception as e:
                    # 工具执行异常也不能杀掉整个对话
                    result = f"ERROR: 工具执行失败（{type(e).__name__}: {e}），请向用户说明。"

            print(f"  [{step}] {name}({args})")
            print(f"       -> {result}")
            history.append({"role": "tool", "tool_call_id": call.id, "content": str(result)})

    return "超过最大轮数，已停止"


if __name__ == "__main__":
    history = create_history()
    print("客服助手已就绪。试试：查一下订单 A123 到哪了\n")
    while True:
        q = input("你：").strip()
        if q == "exit":
            break
        if not q:
            continue
        print(f"AI:{run_agent(q, history)}\n")