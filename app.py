import streamlit as st
from langchain_core.messages import HumanMessage, AIMessage

from router_graph import handle_query
from logger import get_stats

st.set_page_config(page_title="Support Escalation Router")
st.title("Support Escalation Router")
st.caption("Tier-1 fast agent handles the easy stuff. Low confidence -> auto-escalates to Tier-2 specialist agent.")

if "history" not in st.session_state:
    st.session_state.history = []

with st.sidebar:
    st.header("Resolution Stats")
    stats = get_stats()
    st.metric("Resolved by Tier 1", stats["tier1"])
    st.metric("Escalated to Tier 2", stats["tier2"])
    if st.button("Refresh stats"):
        st.rerun()
    st.divider()
    if st.button("Clear conversation"):
        st.session_state.history = []
        st.rerun()

    st.divider()
    st.metric("Made By Hardik..!!", None)

# render past messages
for msg in st.session_state.history:
    role = "user" if isinstance(msg, HumanMessage) else "assistant"
    with st.chat_message(role):
        st.write(msg.content)

question = st.chat_input("Ask a support question...")

if question:
    st.session_state.history.append(HumanMessage(content=question))
    with st.chat_message("user"):
        st.write(question)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            # pass everything BEFORE this new question as context
            result = handle_query(question, st.session_state.history[:-1])
        st.write(result["final_answer"])
        badge = "🟢 Tier 1" if result["resolved_by"] == "tier1" else "🔴 Escalated to Tier 2"
        st.caption(f"{badge} · Tier-1 confidence was {result['confidence']}%")

    st.session_state.history.append(AIMessage(content=result["final_answer"]))
