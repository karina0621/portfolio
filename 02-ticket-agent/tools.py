import json
import os
import re
from uuid import uuid4

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
TICKET_FILE = os.path.join(DATA_DIR, "tickets.json")

# 服务端待确认状态：pending_id -> {"payload": {...}, "status": "WAIT_CONFIRM" / "CONFIRMED"}
# 关键：status 只能由代码（mark_confirmed，用户确认动作触发）修改，模型改不了
PENDING = {}

# —— 用户确认文本的判定（只认整句肯定，先排除否定）——
# 之前的写法是子串匹配："不同意""不确认""可以帮我查一下吗""好像还没到"都会误触发。
_NEGATION = re.compile(r"(不|别|不要|先别|暂不|没有?)\s*(确认|同意|可以|好|要)")
_CONFIRM_FULL = re.compile(r"(确认|确定|同意|是的|可以|好的|没问题|好|y|yes)", re.IGNORECASE)


def is_confirm(text):
    """用户是否明确表示确认：排除否定句后，必须整句就是肯定词。"""
    q = (text or "").strip().strip("。.!！?？~～ ")
    if not q:
        return False
    if _NEGATION.search(q):
        return False
    return bool(_CONFIRM_FULL.fullmatch(q))


def latest_pending_id():
    """返回最近一个仍待确认的 pending_id（只看 WAIT_CONFIRM）。没有则返回 None。"""
    for pid, p in reversed(list(PENDING.items())):
        if p["status"] == "WAIT_CONFIRM":
            return pid
    return None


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


def create_ticket(order_id, issue, pending_id=None):
    """写操作：两段式（服务端 pending 状态机）。

    第一次调用（不传 pending_id）：只登记待确认内容，返回 pending_id，不落库。
    用户确认后，由代码层 mark_confirmed() 把状态置为 CONFIRMED（模型不能改状态）。
    第二次调用（传 pending_id）：校验 pending_id + 状态 + 参数快照一致 → 才真正写入。
    """
    if pending_id is None:
        pid = uuid4().hex[:8]
        PENDING[pid] = {
            "payload": {"order_id": order_id, "issue": issue},
            "status": "WAIT_CONFIRM",
        }
        return (
            f"NEED_CONFIRM: 即将为订单 {order_id} 创建工单，问题描述：{issue}。"
            f"pending_id={pid}。请向用户确认。"
        )

    p = PENDING.get(pending_id)
    if not p:
        return "ERROR: pending_id 不存在或已失效，请重新发起创建工单。"
    if p["status"] != "CONFIRMED":
        return "ERROR: 尚未确认，不能写入。请先让用户明确确认。"
    # 防"确认 A 单、写入 B 单"：参数必须与确认时的快照一致
    if p["payload"] != {"order_id": order_id, "issue": issue}:
        return "ERROR: 参数与确认内容不一致，请重新确认。"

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
    PENDING.pop(pending_id, None)   # 执行后删除 → 同一个 pending_id 不能执行第二次
    return f"工单已创建：{ticket['ticket_id']}（订单 {order_id}，状态：待处理）"


def mark_confirmed(pending_id=None):
    """用户确认动作 → 由代码把指定 pending 状态置为 CONFIRMED（模型无法调用这个函数）。

    必须传入 pending_id：只确认最近那一个由 agent 传进来；不允许不带 id 批量确认。
    返回 True 表示确实标记了；False 表示没有这个待确认项或状态不对。
    """
    if not pending_id:
        return False
    p = PENDING.get(pending_id)
    if p and p["status"] == "WAIT_CONFIRM":
        p["status"] = "CONFIRMED"
        return True
    return False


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