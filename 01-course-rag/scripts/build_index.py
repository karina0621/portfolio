"""建索引：加载 -> 切分 -> 向量化 -> 存 Chroma"""

import os
import shutil
import sys
import tempfile
import warnings

# 1. 让 Python 找到项目根下的 core 包
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

# 2. TEMP 补丁（chromadb 需要，必须在 import 之前）
TEMP_DIR = os.path.join(BASE_DIR, "_tmp")
os.makedirs(TEMP_DIR, exist_ok=True)
os.environ["TEMP"] = TEMP_DIR
os.environ["TMP"] = TEMP_DIR
tempfile.tempdir = TEMP_DIR

# 3. 向量模型离线
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma

from core.config import RAW_DIR, INDEX_DIR, MODEL_PATH, CHUNK_SIZE, CHUNK_OVERLAP
from core.loader import load_documents

warnings.filterwarnings("ignore")


def main():
    print("1. 加载文档")
    docs = load_documents(RAW_DIR)
    total_chars = sum(len(d.page_content) for d in docs)
    print(f"   共 {len(docs)} 个文档，{total_chars} 字符")

    print("\n2. 切分")
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", "。", "！", "？", "，", ""],
    )
    chunks = splitter.split_documents(docs)
    print(f"   切成 {len(chunks)} 段")

    print("\n3. 加载向量模型")
    embeddings = HuggingFaceEmbeddings(
        model_name=MODEL_PATH,
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True},
        show_progress=False,
    )
    print("   模型加载完成")

    print("\n4. 建库")
    if os.path.exists(INDEX_DIR):
        shutil.rmtree(INDEX_DIR)
    db = Chroma.from_documents(chunks, embeddings, persist_directory=INDEX_DIR)
    total = len(db.get()["ids"])
    print(f"   入库完成，共 {total} 条")


if __name__ == "__main__":
    main()