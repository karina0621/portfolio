import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import streamlit as st

from agent import create_history, run_agent

st.set_page_config(page_title="客服工单助手", page_icon="🎧")
st.title("🎧 客服工单助手")
st.caption("可查订单、查物流、查政策、建工单、转人工")

if "history" not in st.session_state:
    st.session_state.history = create_history()
if "messages" not in st.session_state:
    st.session_state.messages = []

for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])

question = st.chat_input("比如：查一下订单 A123；或者：帮我建个工单")

if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("处理中..."):
            answer = run_agent(question, st.session_state.history)
        st.markdown(answer)

    st.session_state.messages.append({"role": "assistant", "content": answer})