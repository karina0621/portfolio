# Python 基础语法笔记

> 15 天 Python 学习路线的语法速查笔记，覆盖环境、数据类型、流程控制、函数、文件、异常、类与对象、HTTP 请求，以及大模型 API 调用与流式输出。

## 目录

- [第1天：配置环境](#第1天配置环境)
- [第2天：变量和数据类型](#第2天变量和数据类型)
- [第3天：条件判断 if 语句](#第3天条件判断-if-语句)
- [第4天：循环（for 循环）](#第4天循环for-循环)
- [第5天：while 循环 + 列表进阶操作](#第5天while-循环--列表进阶操作)
- [第6天：函数（function）](#第6天函数function)
- [第7天：字典进阶 + 文件读取](#第7天字典进阶--文件读取)
- [第8天：异常处理 + 模块导入](#第8天异常处理--模块导入)
- [第9天：类与对象](#第9天类与对象)
- [第10天：HTTP 请求（requests）+ 调用公共 API](#第10天http-请求requests--调用公共-api)
- [第13天：大模型 API 调用 + Prompt 工程](#第13天大模型-api-调用--prompt-工程)
- [第14天：Prompt 进阶 + 结构化输出](#第14天prompt-进阶--结构化输出)
- [第15天：流式输出 + Token 计算 + Function Calling 基础](#第15天流式输出--token-计算--function-calling-基础)

---

## 第1天：配置环境

| 函数 | 作用 |
| --- | --- |
| `print()` | 打印 / 输出 |

---

## 第2天：变量和数据类型

| 函数 | 作用 |
| --- | --- |
| `str()` | 字符串 |
| `int()` | 整数 |
| `float()` | 浮点数 |
| `type()` | 专门用来查看数据类型的函数 |

---

## 第3天：条件判断 if 语句

**布尔值**：`True`（真）、`False`（假），是 Python 里面两个特殊关键字，**首字母必须大写**。

### 比较运算符

| 符号 | 含义 | 例子（假设 a=5, b=3） | 结果 |
| --- | --- | --- | --- |
| `==` | 等于 | `a == b` | False |
| `!=` | 不等于 | `a != b` | True |
| `>` | 大于 | `a > b` | True |
| `<` | 小于 | `a < b` | False |
| `>=` | 大于等于 | `a >= 5` | True |
| `<=` | 小于等于 | `b <= 3` | True |

### 语法说明

- `if ...:` 满足条件执行属于 if 的代码块，if 下面首行缩进 4 个空格，表示属于它的代码块。
- `else:` 否则；当 if 条件不满足时，执行 else 的代码块。
- `elif`（else if 的缩写）`...:` 如果不是，再判断；判断成功，执行对应代码，跳过后面所有。
- `input("提示文字")`：程序会暂停，等待用户输入，用户按回车后输入内容以字符串形式返回。
- `int(score_str)`：把字符串 `"82"` 转成整数 `82`。如果不转，直接用 `"82" >= 90` 会报错（字符串和数字不能比较）。

---

## 第4天：循环（for 循环）

### 列表

```python
列表名 = [ , , , , ]
```

`students = ["小明", "小红", "小刚"]`：创建一个列表，里面放了三个字符串。列表用方括号 `[]` 表示，元素用逗号分隔。

### for 循环

```python
for 临时变量名 in 列表:
    # 循环体
```

`for name in students:` 这是循环的"头部"，意思是："对于 students 这个列表中的每一个元素，依次把它取出来，临时存到变量 name 里，然后执行下面缩进的代码块。"

### range()

| 写法 | 生成的序列 | 说明 |
| --- | --- | --- |
| `range(5)` | 0,1,2,3,4 | 从 0 开始，到 5 之前结束（不包含 5） |
| `range(2, 6)` | 2,3,4,5 | 从 2 开始，到 6 之前结束 |
| `range(1, 10, 2)` | 1,3,5,7,9 | 从 1 开始，到 10 之前，每次 +2（步长） |

### 其他常用

- `len(列表名)`：内置函数，返回列表的长度（元素个数）。
- `break`：立刻终止整个循环，不再遍历剩余元素。
- `continue`：跳过当前这一次，直接进入下一次循环。

---

## 第5天：while 循环 + 列表进阶操作

### for 与 while 的取舍

- **for 循环**：适合"遍历已知数据"。
- **while 循环**：适合"当某个条件成立时一直执行，直到条件不成立为止"。

```python
while 条件:
    # 循环体
```

只要条件为 `True`（真），就一直执行代码块。写 while 循环时**一定要保证循环条件会在某个时刻变为 False**（假），否则就是死循环！

### 列表的增、删、改、查

| 操作 | 方法 / 语法 | 说明 |
| --- | --- | --- |
| 末尾添加 | `列表.append(元素)` | 在列表末尾添加一个元素 |
| 指定位置插入 | `列表.insert(索引, 元素)` | 在索引位置插入元素，原元素后移 |
| 删除指定值 | `列表.remove(值)` | 删除第一个匹配的元素，不存在会报错 |
| 删除末尾 | `列表.pop()` | 删除并返回末尾元素 |
| 删除指定位置 | `列表.pop(索引)` | 删除并返回指定位置的元素 |
| 修改 | `列表[索引] = 新值` | 直接赋值替换 |
| 访问 | `列表[索引]` | 通过索引获取元素（索引从 0 开始） |
| 长度 | `len(列表)` | 返回列表元素个数 |
| 成员检查 | `值 in 列表` | 返回 True / False |

---

## 第6天：函数（function）

把代码封装成工具。

### 基础语法

```python
def 函数名(参数1, 参数2):
    # 函数体
    return 返回值
```

### 要点

- `def 函数名(参数1, 参数2=默认值)`：定义函数时给参数一个默认值，调用时如果不传这个参数，就用默认值。
- `return 返回值`：
  - 可以把计算结果返回给调用者，方便后续使用；
  - 结束函数执行，并把结果返回；函数中遇到 `return` 后，后面的代码不再执行；
  - 没有 `return` 的函数默认返回 `None`，`None` 在 Python 中表示"空"的特殊值。
- `return 返回值, 返回值`：实际上返回了一个元组，可以用多个变量接收。

---

## 第7天：字典进阶 + 文件读取

为 API 调用打地基。

### 字典

```python
字典名 = {键: 值, 键: 值, ......}
```

- `key`（键）、`value`（值）
- `字典.keys()`：获取所有键
- `字典.values()`：获取所有值
- `字典.items()`：获取所有键值对
- `字典.get("键", "默认值")`：安全获取值，键不存在时返回默认值，不报错
- `字典.update({"键": "值", ......})`：批量更新或添加，有则改，无则加
- `字典.pop()`：删除并返回值

**同时遍历键和值（固定写法，未来解析 JSON 时天天用）**：

```python
for key, value in 字典.items():
    ...
```

**访问嵌套数据**：

```python
字典名["键"]["键"]...["列表键"][指定列表中的元素索引]
```

**安全访问嵌套，避免报错**：

```python
字典名.get("键", {}).get("键", {})...
```

### 文件读写基本格式

```python
with open("文件名.txt", "模式", encoding="utf-8") as f:
    f.write("内容")            # 写入
    临时变量 = f.read()        # 一次性读取全部内容
    临时变量 = f.readlines()   # 读取所有行，返回列表
```

### 文件打开模式

| 模式 | 含义 | 文件不存在时 | 文件存在时 |
| --- | --- | --- | --- |
| `"r"` | 读取 | 报错 | 正常读取 |
| `"w"` | 写入 | 创建新文件 | 清空后写入 |
| `"a"` | 追加 | 创建新文件 | 在末尾追加 |

### 要点

- `open(文件名, 模式, encoding="utf-8")`：打开文件，指定编码，防止中文乱码。
- `with ... as f:`：自动管理文件开关，代码块结束后自动关闭文件，不需要手动 `f.close()`。
- `f.write("字符串\n")`：写入字符串不会自动换行，需要手动加 `\n`。
- `临时变量名.strip()`：用来去掉每行末尾的换行符 `\n`，否则打印时会多空一行。

---

## 第8天：异常处理 + 模块导入

### 基础语法

```python
try:
    # 可能出错的代码
except 异常类型:
    # 出错时执行的代码
else:
    # 没有异常时执行
finally:
    # 无论是否异常都执行
```

### 四个关键字

| 关键字 | 作用 |
| --- | --- |
| `try` | 放可能出错的代码 |
| `except` | 捕获并处理异常 |
| `else` | 没有异常时执行 |
| `finally` | 无论是否异常都执行（常用于清理资源） |

### 执行流程与要点

- try 块中某行出错，立刻跳到对应 except 块，不再执行 try 中剩余的代码。
- `except ValueError:` 表示只捕获"值错误"这种异常。
- except 捕获到异常后，程序不会自动终止，而是跳过 try 中剩余的代码，继续执行后面的代码。
- 执行路径：**try 里出错 → 跳到 except → except 执行完 → 继续执行 try/except 后面的代码**。
  如果后面的代码依赖 try 里成功赋值的变量，就会因为变量没定义而报错。用 `else` 把依赖代码包起来，就能避免。
- 不确定异常类型时，可以用 `except Exception as e:` 捕获所有异常，并打印错误信息。
- 可连续使用多个 `except` 捕获多种异常。

### 加 else 的作用

```python
try:
    money = float(money_stu)
except ValueError:
    print("请输入数字！")
else:
    a = money * data["rates"]["USD"]   # 只有没异常时才执行
    print(...)
```

### 主动抛出异常 raise

有时候，程序需要主动报错，比如参数不符合要求时。

```python
def set_age(age):
    if age < 0 or age > 150:
        raise ValueError("年龄必须在0到150之间")
    print("年龄设置成功：" + str(age))

try:
    set_age(200)
except ValueError as e:
    print("出错了：" + str(e))
```

**正确输出**：

```text
出错了：年龄必须在0到150之间
```

**重难点**：`raise` 主动触发异常，`as e` 可以获取异常对象，`str(e)` 打印异常信息。

### 模块导入

```python
import 模块名                          # 导入整个模块
from 模块名 import 模块中的函数         # 导入特定函数
import 模块名 as 别名                   # 给模块起别名
```

### 常用模块

| 模块 | 用途 | 常用函数 / 属性 |
| --- | --- | --- |
| `random` | 随机数 | `randint(a,b)`、`choice(list)`、`shuffle(list)` |
| `os` | 操作系统交互 | `os.getcwd()`、`os.listdir()`、`os.path.exists()` |
| `sys` | 系统相关 | `sys.version`、`sys.exit()` |
| `datetime` | 日期时间 | `datetime.datetime.now()`、`datetime.date.today()` |
| `time` | 时间 | `time.sleep(秒)`、`time.time()` |
| `json` | JSON 处理 | `json.dumps()`、`json.loads()`（后续重点） |

---

## 第9天：类与对象

用"模板"批量创建数据。

### 基础语法

```python
class 类名:
    def __init__(self, 参数):
        self.属性 = 参数

    def 方法名(self):
        # 方法体
```

- 类名一般用**大写字母开头**。
- `__init__` 是初始化方法，创建对象时自动调用，用来给属性赋值。

### 创建与使用
调用方法：先创建对象（`对象名 = 类名(参数)`），再用 `对象.方法名()` 调用；
方法内部用 `self.属性` 访问自己的属性，外部用 `对象名.属性`。

| 操作 | 写法 |
| --- | --- |
| 创建对象 | `对象名 = 类名(参数, 参数, ...)` |
| 调用方法 | `对象.方法名()` |
| 方法内部访问属性 | `self.属性` |
| 外部访问对象属性 | `对象名.属性` |

> 继承：另见第 9 天详细内容。

---

## 第10天：HTTP 请求（requests）+ 调用公共 API

### GET 请求示例

```python
import requests

# 向 GitHub API 发送 GET 请求，获取用户信息
url = "https://api.github.com/users/github"
response = requests.get(url)

print("状态码：", response.status_code)          # 200 表示成功
print("返回数据类型：", type(response.json()))

# 解析 JSON（本质是字典）
data = response.json()
print("用户名：", data["login"])
print("粉丝数：", data["followers"])
```

### 代码解释

- `url = "https://api.github.com/users/github"`：url 是"网址"的意思（Uniform Resource Locator 的缩写）。这行是把一个网址存到变量 url 里。这个网址是 GitHub 提供的 API 接口，专门用来返回用户信息。
- `requests.get(url)`：用 requests 库向这个网址发送一个 GET 请求，相当于"访问这个网址，把返回的数据拿回来"。
- `response`：存的是服务器返回的"响应对象"，里面包含了状态码、返回内容等信息。
- `response.status_code`：获取 HTTP 状态码。200 表示成功，404 表示找不到，500 表示服务器错误。
- `response.json()`：把服务器返回的 JSON 字符串转成 Python 字典。JSON 是一种数据格式，长得就像字典。
- `type(...)`：查看数据类型，这里会显示 `<class 'dict'>`，说明转成了字典。
- `data["login"]`：从字典里取出键为 `"login"` 的值，也就是用户名。
- `data["followers"]`：取出粉丝数。

**正确输出**：

```text
状态码： 200
返回数据类型： <class 'dict'>
用户名： github
粉丝数： 12345
```

（粉丝数会变化，具体数字以实际为准）

### 重难点

- `requests.get(url)` 发送 GET 请求，返回 Response 对象。
- `response.status_code` 获取状态码，200 表示成功。
- `response.json()` 把返回的 JSON 转成 Python 字典。
- 返回值是嵌套字典，需要一层层取值。

---

## 第13天：大模型 API 调用 + Prompt 工程

### messages 机制

- `messages`：对话消息列表，是一个列表，可以用对列表的方式对它进行增删改查。
- `messages.append`：在列表末尾追加，不断将新内容写入，形成一个拥有所有消息的列表，从而实现上下文记忆。需要重复提问的时候写，AI 回复的时候也要写入，调用的时候直接调用整个列表。
- `system` 消息通常放在最前面，用来设定 AI 的性格和规则。
- `reply = response.choices[0].message.content`：取出模型的回复内容。

> 大模型的对话是靠 `messages` 列表维护的。每条消息有 `role` 和 `content`。

### 三种角色

| 角色 | 含义 | 示例 |
| --- | --- | --- |
| `system` | 系统提示，设定 AI 的身份和行为 | "你是一个专业的 Python 导师" |
| `user` | 用户输入 | "请解释一下什么是变量" |
| `assistant` | AI 的回复（历史记录） | "变量是存储数据的盒子……" |

### 完整调用示例

```python
from openai import OpenAI

# 1. 创建客户端，填入你的 API Key
client = OpenAI(
    api_key="sk-你的Key",                 # 替换成你刚才复制的 Key
    base_url="https://api.deepseek.com"   # DeepSeek 的接口地址
)

# 2. 发送请求
response = client.chat.completions.create(
    model="deepseek-chat",                # 模型名称
    messages=[
        {"role": "user", "content": "1+1等于几？"}
    ]
)

# 3. 打印回复
print(response.choices[0].message.content)
```

### 代码解释

- `from openai import OpenAI`：导入 OpenAI 客户端类。虽然叫 OpenAI，但通过修改 `base_url`，可以连接 DeepSeek 等兼容平台。
- `client = OpenAI(...)`：创建一个客户端对象。`api_key` 填你的密钥，`base_url` 填 DeepSeek 的接口地址。
- `client.chat.completions.create(...)`：发送对话请求，这是固定写法。
- `model="deepseek-chat"`：指定使用的模型。DeepSeek 常用 `deepseek-chat`（通用对话）。
- `messages=[...]`：对话消息列表，每条消息是一个字典，包含 `role`（角色）和 `content`（内容）。
- `response.choices[0].message.content`：从返回结果中取出模型回复的文本。

---

## 第14天：Prompt 进阶 + 结构化输出

让 AI 按格式"吐数据"。

### 在代码中读取环境变量

```python
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()                          # 加载 .env 文件
api_key = os.getenv("DEEPSEEK_API_KEY")  # 读取环境变量

client = OpenAI(api_key=api_key, base_url="https://api.deepseek.com")
```

> 把密钥写进 `.env` 文件再用 `load_dotenv()` 读取，可以避免 Key 直接暴露在代码里。

### 核心知识点总结

- `json.loads()`（load string）：将 JSON 字符串转成 Python 字典。
- `json.dumps()`（dump string）：将 Python 字典转成 JSON 字符串。
- `f.write()`：只能写入字符串，写入前必须转换格式。

---

## 第15天：流式输出 + Token 计算 + Function Calling 基础

### 流式输出的开启

```python
stream=True
```

- 使用流式输出后，返回的将不再是完整的对象，而是一个迭代器，一堆数据块。
- 流式输出不能直接用于 `response.choices[0].message.content`，要用 `delta`。

### 完整示例

```python
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(api_key=os.getenv("DEEPSEEK_API_KEY"), base_url="https://api.deepseek.com")

response = client.chat.completions.create(
    model="deepseek-chat",
    messages=[{"role": "user", "content": "请用100字介绍一下Python"}],
    stream=True   # 开启流式输出
)

for chunk in response:
    content = chunk.choices[0].delta.content
    if content:
        print(content, end="", flush=True)
print()  # 最后换行
```

### 代码解释

- `stream=True`：告诉 API 开启流式模式。此时返回的不再是完整对象，而是一个迭代器，可以逐块获取数据。
- `for chunk in response:`：循环遍历每个数据块。
- `chunk.choices[0].delta.content`：每个块里包含一小段文字，用 `.delta.content` 获取。注意流式模式下用 `delta` 而不是 `message`。
- `print(content, end="", flush=True)`：不换行、立即输出，实现打字机效果。`flush=True` 强制刷新缓冲区。
- 循环结束后 `print()` 换行。
- `stream=True` 时，`response` 是可迭代对象，不是一次性返回的响应。
- 每个块里的 `delta.content` 可能是 `None`（比如最后一个块），所以需要 `if content:` 判断。
- 流式输出不能直接用于 `response.choices[0].message.content`，要用 `delta`。

### 流式模式下的多轮对话记忆

设置一个空字符串来接收最后打印的所有消息，再写回 `messages`：

```python
full_reply = ""

print("AI: ", end="", flush=True)
for chunk in response:
    content = chunk.choices[0].delta.content
    if content:
        print(content, end="", flush=True)
        full_reply += content
print()

messages.append({"role": "assistant", "content": full_reply})
```
