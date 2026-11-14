"""临时自检脚本：验证 loader 能读到所有文档。"""

import os
import sys

# 让 Python 能找到项目根目录下的 core 包
# 运行 scripts/check_loader.py 时，sys.path[0] 是 scripts/，不是项目根
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.config import RAW_DIR
from core.loader import load_documents


def main():
    print(f"原始文档目录：{RAW_DIR}\n")

    docs = load_documents(RAW_DIR)

    total_chars = sum(len(d.page_content) for d in docs)
    print(f"\n合计：{len(docs)} 个文档，{total_chars} 字符")


if __name__ == "__main__":
    main()