import json
import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(r"C:\Users\lgh\Desktop\dhs\ai_learning\.env")
client = OpenAI(api_key=os.getenv("DEEPSEEK_API_KEY"), base_url="https://api.deepseek.com")

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "查询指定城市的当前天气，返回温度和天气状况",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {"type": "string", "description": "城市名称，如北京、上海"}
                },
                "required": ["city"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calculate",
            "description": "计算一个数学表达式，支持加减乘除和括号，例如 25*9/5+32",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {"type": "string", "description": "数学表达式字符串"}
                },
                "required": ["expression"],
            },
        },
    },
]


def get_weather(city):
    fake = {"北京": 25, "上海": 28, "广州": 31}
    temp = fake.get(city, 20)
    return f"{city}今天晴，{temp}°C"


def calculate(expression):
    allowed = set("0123456789+-*/(). ")
    if not set(expression) <= allowed:
        return "表达式包含不允许的字符"
    try:
        return str(eval(expression))
    except Exception as e:
        return f"计算失败：{e}"


TOOL_MAP = {"get_weather": get_weather, "calculate": calculate}


def run_agent(question, max_steps=5):
    messages = [{"role": "user", "content": question}]
    for step in range(1, max_steps + 1):
        resp = client.chat.completions.create(
            model="deepseek-chat", messages=messages, tools=TOOLS, tool_choice="auto"
        )
        msg = resp.choices[0].message

        if not msg.tool_calls:
            print(f"\n[第 {step} 轮] 模型直接回答")
            return msg.content

        print(f"\n[第 {step} 轮] 模型决定调用 {len(msg.tool_calls)} 个工具")
        messages.append(msg)
        for call in msg.tool_calls:
            name = call.function.name
            args = json.loads(call.function.arguments)
            result = TOOL_MAP[name](**args)
            print(f"  -> {name}({args}) = {result}")
            messages.append({"role": "tool", "tool_call_id": call.id, "content": result})

    return "超过最大轮数，已停止"


print("=" * 60)
print("测试 1：需要连续调两个工具")
print(run_agent("北京现在多少度？把它换算成华氏度，公式是 摄氏度*9/5+32"))

print("\n" + "=" * 60)
print("测试 2：不需要工具")
print(run_agent("你好，介绍一下你自己"))

print("\n" + "=" * 60)
print("测试 3：需要比较两个城市")
print(run_agent("北京和上海哪个更热？差几度？"))
