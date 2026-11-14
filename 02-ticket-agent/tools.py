import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
TICKET_FILE = os.path.join(DATA_DIR, "tickets.json")


def _load_json(path):
    if not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def query_order(order_id):
    orders = _load_json(os.path.join(DATA_DIR, "orders.json"))
    for o in orders:
        if o["order_id"].lower() == order_id.lower():
            return f"订单 {order_id}：{o['product']}，{o['amount']} 元，状态：{o['status']}"
    return f"没有找到订单 {order_id}，请确认订单号。"


def query_logistics(order_id):
    fake = {
        "A123": "已从北京仓发出，预计明天送达",
        "B456": "尚未发货，仓库备货中",
        "C789": "已签收，签收人：本人",
    }
    if order_id.upper() in fake:
        return f"订单 {order_id} 物流：{fake[order_id.upper()]}"
    return f"没有订单 {order_id} 的物流信息。"


def search_faq(keyword):
    faqs = _load_json(os.path.join(DATA_DIR, "faq.json"))
    for f in faqs:
        if f["keyword"] in keyword:
            return f"[FAQ] {f['keyword']}：{f['answer']}"
    return "知识库里没有找到相关说明。"


def create_ticket(order_id, issue, confirmed=False):
    """危险操作：必须 confirmed=True 才真正写入"""
    if not confirmed:
        return (
            f"NEED_CONFIRM: 即将为订单 {order_id} 创建工单，问题描述：{issue}。"
            "请先向用户确认，用户同意后再调用 create_ticket(confirmed=True)。"
        )

    tickets = _load_json(TICKET_FILE)
    ticket = {
        "ticket_id": f"T{len(tickets) + 1:03d}",
        "order_id": order_id,
        "issue": issue,
        "status": "待处理",
    }
    tickets.append(ticket)
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(TICKET_FILE, "w", encoding="utf-8") as f:
        json.dump(tickets, f, ensure_ascii=False, indent=2)
    return f"工单已创建：{ticket['ticket_id']}（订单 {order_id}，状态：待处理）"


def transfer_to_human(reason):
    return f"已转接人工客服，原因：{reason}。人工客服将在 5 分钟内接入。"

def list_tickets(order_id=None):
    """列出工单，可按订单号过滤"""
    tickets = _load_json(TICKET_FILE)
    if not tickets:
        return "目前没有工单记录。"
    if order_id:
        tickets = [t for t in tickets if t["order_id"].lower() == order_id.lower()]
        if not tickets:
            return f"订单 {order_id} 没有工单记录。"
    lines = [f"{t['ticket_id']}｜订单 {t['order_id']}｜{t['issue']}｜{t['status']}" for t in tickets]
    return "工单列表：\n" + "\n".join(lines)