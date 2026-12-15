"""命令行入口：连续提问，输入 exit 退出。"""

import os
import sys
import tempfile
import warnings

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

TEMP_DIR = os.path.join(BASE_DIR, "_tmp")
os.makedirs(TEMP_DIR, exist_ok=True)
os.environ["TEMP"] = TEMP_DIR
os.environ["TMP"] = TEMP_DIR
tempfile.tempdir = TEMP_DIR

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

warnings.filterwarnings("ignore")

from core.qa import QA


def main():
    print("正在加载模型和索引...")
    qa = QA()
    print("就绪。输入问题，输入 exit 退出。\n")

    while True:
        question = input("你：").strip()

        if question == "exit":
            break
        if not question:
            continue

        result = qa.ask(question)

        print(f"\nAI:{result['answer']}")
        if result["sources"]:
            print("来源：" + "、".join(f"[{i}] {s}" for i, s in enumerate(result["sources"], 1)))
        if not result["used_llm"]:
            print("（未调用大模型，被阈值过滤）")
        print()


if __name__ == "__main__":
    main()