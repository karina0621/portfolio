"""项目配置：所有路径和参数集中在这里，其他文件只引用，不自己写死。"""

import os

# __file__ 是当前文件（config.py）的路径
# abspath 转成绝对路径，dirname 取它所在的文件夹
# 两次 dirname：core/config.py -> core/ -> 项目根
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
INDEX_DIR = os.path.join(BASE_DIR, "data", "index")

# 中文向量模型：优先用环境变量 BGE_MODEL_PATH，否则用项目内 models/ 目录
# 下载方式见 README「快速开始」第 3 步
# （不写绝对路径：别人 clone 下来没有你的 C:\Users\... 目录）
MODEL_PATH = os.getenv(
    "BGE_MODEL_PATH",
    os.path.join(BASE_DIR, "models", "bge-small-zh-v1.5"),
)

# 切分参数
CHUNK_SIZE = 350
CHUNK_OVERLAP = 50

# 支持的文档格式
SUPPORTED_EXTS = (".md", ".txt")