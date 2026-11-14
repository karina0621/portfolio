"""问答：检索 -> 阈值 -> Prompt -> 带引用回答"""

import os

from dotenv import load_dotenv
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from openai import OpenAI

from core.config import INDEX_DIR, MODEL_PATH

load_dotenv()

# 距离阈值：小于它才算"相关"
# 本项目实测：相关问题 0.40~0.75，超纲问题 1.33
THRESHOLD = 1.1


class QA:
    def __init__(self):
        self.embeddings = HuggingFaceEmbeddings(
            model_name=MODEL_PATH,
            model_kwargs={"device": "cpu"},
            encode_kwargs={"normalize_embeddings": True},
            show_progress=False,
        )
        self.db = Chroma(persist_directory=INDEX_DIR, embedding_function=self.embeddings)
        self.client = OpenAI(
            api_key=os.getenv("DEEPSEEK_API_KEY"),
            base_url="https://api.deepseek.com",
        )

    def ask(self, question, k=3):
        pairs = self.db.similarity_search_with_score(question, k=k)
        good = [(doc, score) for doc, score in pairs if score < THRESHOLD]

        if not good:
            return {
                "answer": "根据现有资料无法回答。",
                "sources": [],
                "used_llm": False,
            }

        parts = []
        for i, (doc, score) in enumerate(good, start=1):
            src = doc.metadata.get("source", "未知")
            parts.append(f"[{i}] 来源：{src}\n{doc.page_content}")
        context = "\n\n".join(parts)

        prompt = f"""你是一个严谨的课程资料助手。
请只根据下面提供的资料回答问题，不要使用资料以外的知识。
回答时在句尾用 [1][2] 标注依据。
如果资料里没有答案，必须回答：根据现有资料无法回答。

【资料】
{context}

【问题】
{question}
"""

        resp = self.client.chat.completions.create(
            model="deepseek-chat",
            messages=[{"role": "user", "content": prompt}],
            temperature=0,
        )

        return {
            "answer": resp.choices[0].message.content,
            "sources": list(dict.fromkeys(doc.metadata.get("source") for doc, _ in good)),
            "used_llm": True,
        }