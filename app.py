"""
Enhanced Streamlit UI for CarePlus AI Clinic
- Modern sidebar redesign
- Better branding
- Improved UX
Run: streamlit run app.py
"""

import asyncio
import uuid
import streamlit as st
from langchain_core.messages import AIMessage
from graph.workflow import build_faq_only_workflow, build_workflow

# ---------------- Helper ----------------
def _extract_text(messages) -> str:
    for msg in reversed(messages):
        if not isinstance(msg, AIMessage):
            continue
        content = msg.content
        if isinstance(content, str) and content.strip():
            return content
        if isinstance(content, list):
            parts = [b["text"] for b in content if isinstance(b, dict) and b.get("type") == "text"]
            if parts:
                return "\n".join(parts)
    return "⚠️ I couldn't generate a response. Please try again."

# ---------------- Page Config ----------------
st.set_page_config(
    page_title="CarePlus AI Clinic",
    page_icon="💙",
    layout="centered",
)

# ---------------- Session Init ----------------
if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())[:8]
if "user_id" not in st.session_state:
    st.session_state.user_id = "guest_user"
if "messages" not in st.session_state:
    st.session_state.messages = []
if "mode" not in st.session_state:
    st.session_state.mode = "faq_only"
if "graph" not in st.session_state:
    st.session_state.graph = build_faq_only_workflow()

# ---------------- Connect MCP ----------------
def connect_full_system():
    try:
        graph, client = asyncio.run(build_workflow())
        st.session_state.graph = graph
        st.session_state.mode = "full"
        return True
    except Exception as e:
        st.error(f"❌ Connection failed: {e}")
        return False

# ---------------- Sidebar (Redesigned) ----------------
with st.sidebar:
    st.markdown("## 💙 CarePlus AI")
    st.caption("Smart Healthcare Assistant")

    st.divider()

    # System Status Card
    st.markdown("### ⚙️ System Status")
    if st.session_state.mode == "faq_only":
        st.warning("Limited Mode")
        if st.button("Enable Full AI System"):
            with st.spinner("Connecting..."):
                if connect_full_system():
                    st.success("System Ready")
                    st.rerun()
    else:
        st.success("All Systems Active")

    st.divider()

    # User Card
    st.markdown("### 👤 User Profile")
    st.session_state.user_id = st.text_input("User ID", st.session_state.user_id)

    st.divider()

    # Session Card
    st.markdown("### 💬 Session")
    st.code(st.session_state.thread_id, language="text")

    col1, col2 = st.columns(2)
    with col1:
        if st.button("New Chat"):
            st.session_state.thread_id = str(uuid.uuid4())[:8]
            st.session_state.messages = []
            st.rerun()
    with col2:
        if st.button("Clear Chat"):
            st.session_state.messages = []
            st.rerun()

    st.divider()

    # Suggestions Card
    st.markdown("### 💡 Quick Actions")
    if st.session_state.mode == "full":
        st.markdown("""
- 📅 Book appointment
- 👨‍⚕️ Available doctors
- ❌ Cancel booking
- ⏰ Clinic timings
""")
    else:
        st.markdown("""
- ⏰ Clinic hours
- 👨‍⚕️ Doctors list
- 💳 Insurance info
- 📍 Location
""")

    st.divider()
    st.caption("Powered by AI Agents")

# ---------------- Main UI ----------------
st.title("💙 CarePlus AI Clinic")

if st.session_state.mode == "full":
    st.success("Book appointments, check doctors, and more")
else:
    st.info("Ask about clinic services, doctors, and policies")

# ---------------- Chat Display ----------------
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ---------------- Chat Input ----------------
if prompt := st.chat_input("Type your question here..."):
    st.session_state.messages.append({"role": "user", "content": prompt})

    with st.chat_message("user"):
        st.markdown(prompt)

    config = {
        "configurable": {
            "thread_id": st.session_state.thread_id,
            "user_id": st.session_state.user_id,
        }
    }

    with st.chat_message("assistant"):
        with st.spinner("🤖 Processing..."):
            if st.session_state.mode == "full":
                result = asyncio.run(
                    st.session_state.graph.ainvoke(
                        {"messages": [("user", prompt)]}, config
                    )
                )
            else:
                result = st.session_state.graph.invoke(
                    {"messages": [("user", prompt)]}, config
                )

            response = _extract_text(result["messages"])
            st.markdown(response)

    st.session_state.messages.append({"role": "assistant", "content": response})

# ---------------- Footer ----------------
st.divider()
st.caption("© 2026 CarePlus AI Clinic | Intelligent Healthcare Assistant")