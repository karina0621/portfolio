import os
import sys
import tempfile
import warnings

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

TEMP_DIR = os.path.join(BASE_DIR, "_tmp")
os.makedirs(TEMP_DIR, exist_ok=True)
os.environ["TEMP"] = TEMP_DIR
os.environ["TMP"] = TEMP_DIR
tempfile.tempdir = TEMP_DIR
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

warnings.filterwarnings("ignore")

import streamlit as st

from core.qa import QA

st.set_page_config(page_title="课程资料问答", page_icon="📚")
st.title("📚 课程资料问答")
st.caption("5 份课程资料 · bge-small-zh-v1.5 检索 · deepseek-chat 回答")


@st.cache_resource
def get_qa():
    return QA()


qa = get_qa()

if "messages" not in st.session_state:
    st.session_state.messages = []

for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])
        if m.get("sources"):
            st.caption("来源：" + "、".join(f"[{i}] {s}" for i, s in enumerate(m["sources"], 1)))

question = st.chat_input("问点什么，比如：B+ 树为什么适合做索引？")

if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("检索中..."):
            result = qa.ask(question)
        st.markdown(result["answer"])
        if result["sources"]:
            st.caption("来源：" + "、".join(f"[{i}] {s}" for i, s in enumerate(result["sources"], 1)))
        if not result["used_llm"]:
            st.info("未调用大模型（阈值过滤）")

    st.session_state.messages.append({
        "role": "assistant",
        "content": result["answer"],
        "sources": result["sources"],
    })