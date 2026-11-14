"""项目配置：所有路径和参数集中在这里，其他文件只引用，不自己写死。"""

import os

# __file__ 是当前文件（config.py）的路径
# abspath 转成绝对路径，dirname 取它所在的文件夹
# 两次 dirname：core/config.py -> core/ -> 项目根
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
INDEX_DIR = os.path.join(BASE_DIR, "data", "index")

# 中文向量模型（放在 Day18 目录，这里用绝对路径引用）
MODEL_PATH = r"C:\Users\lgh\Desktop\dhs\ai_learning\Day18RAG进阶\models2\bge-small-zh-v1.5"

# 切分参数
CHUNK_SIZE = 350
CHUNK_OVERLAP = 50

# 支持的文档格式
SUPPORTED_EXTS = (".md", ".txt")