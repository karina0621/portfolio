"""评测：跑 20 题，算 k=3 和 top1 命中率"""

import json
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

from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma

from core.config import INDEX_DIR, MODEL_PATH
from core.qa import THRESHOLD

warnings.filterwarnings("ignore")


def main():
    embeddings = HuggingFaceEmbeddings(
        model_name=MODEL_PATH,
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True},
        show_progress=False,
    )
    db = Chroma(persist_directory=INDEX_DIR, embedding_function=embeddings)

    cases_path = os.path.join(BASE_DIR, "eval", "cases.json")
    with open(cases_path, "r", encoding="utf-8") as f:
        cases = json.load(f)

    hit3 = 0
    hit1 = 0
    filtered = 0

    for case in cases:
        question = case["question"]
        expected = case["expected_source"]

        pairs = db.similarity_search_with_score(question, k=3)
        got = [d.metadata.get("source") for d, _ in pairs]

        # 与 core/qa.py 的拒答条件保持一致：top1 不够相关 → 全部过滤（整体拒答）
        if not pairs or pairs[0][1] >= THRESHOLD:
            kept = []
        else:
            kept = [src for (d, score), src in zip(pairs, got) if score < THRESHOLD]
        if not kept:
            filtered += 1

        ok3 = expected in kept
        ok1 = bool(kept) and kept[0] == expected

        hit3 += int(ok3)
        hit1 += int(ok1)

        mark3 = "✓" if ok3 else "✗"
        mark1 = "✓" if ok1 else "✗"
        print(f"{mark3} k3 | {mark1} top1 | {question}")
        print(f"      期望={expected} 实际={kept}")

    n = len(cases)
    print(f"\n共 {n} 题，被阈值全部过滤 {filtered} 题")
    print(f"k=3  命中率：{hit3}/{n} = {hit3 / n * 100:.1f}%")
    print(f"top1 命中率：{hit1}/{n} = {hit1 / n * 100:.1f}%")


if __name__ == "__main__":
    main()