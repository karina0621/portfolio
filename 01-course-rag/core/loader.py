"""文档加载：把 data/raw 下的 md / txt 读成带 source 的 Document 列表。"""

import glob
import os

from langchain_community.document_loaders import TextLoader

from core.config import SUPPORTED_EXTS


def load_documents(raw_dir):
    """读取 raw_dir 下所有支持的文档，返回 Document 列表（每个都带 source）。"""
    all_docs = []

    for path in sorted(glob.glob(os.path.join(raw_dir, "*"))):
        ext = os.path.splitext(path)[1].lower()

        if ext not in SUPPORTED_EXTS:
            print(f"跳过（不支持的格式）：{os.path.basename(path)}")
            continue

        docs = TextLoader(path, encoding="utf-8").load()

        # 统一把 source 改成文件名（默认可能是完整路径）
        for d in docs:
            d.metadata["source"] = os.path.basename(path)

        # 过滤空内容
        docs = [d for d in docs if d.page_content.strip()]

        all_docs.extend(docs)

        chars = sum(len(d.page_content) for d in docs)
        print(f"读入：{os.path.basename(path)}（{chars} 字符）")

    return all_docs

