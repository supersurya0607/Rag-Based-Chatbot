import streamlit as st
import requests
from frontend.components.document_selector import render_document_selector
from frontend.components.answer_renderer import render_structured_answer

API_BASE_URL = "http://localhost:8000"

st.set_page_config(
    page_title="Multilingual Hybrid RAG Chatbot",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("💬 Grounded Multilingual Chatbot")
st.markdown("Ask questions strictly answered by your selected uploaded documents.")

# Render Document Isolation Filter Sidebar Widget
selected_doc_ids = render_document_selector(API_BASE_URL)

# Optional Language Selector Override
st.sidebar.markdown("---")
st.sidebar.markdown("### 🌐 Response Language")
lang_choice = st.sidebar.selectbox(
    "Preferred Language:",
    ["Auto-Detect", "English", "Hindi", "Tamil", "Spanish", "French", "German"]
)
lang_param = None if lang_choice == "Auto-Detect" else lang_choice

# Initialize Session Chat History
if "messages" not in st.session_state:
    st.session_state.messages = []

# Clear Chat History Button
if st.sidebar.button("🧹 Clear Chat History", use_container_width=True):
    st.session_state.messages = []
    st.rerun()

# Display Chat Messages
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        if msg["role"] == "user":
            st.write(msg["content"])
        else:
            render_structured_answer(msg["data"])

# Input User Query
if query := st.chat_input("Ask a question about the selected document(s)..."):
    if not selected_doc_ids:
        st.warning("⚠️ Please select at least one document from the sidebar to ask questions.")
    else:
        # Render User Message
        st.session_state.messages.append({"role": "user", "content": query})
        with st.chat_message("user"):
            st.write(query)

        # Send Request to Backend API
        with st.chat_message("assistant"):
            with st.spinner("Retrieving hybrid evidence & generating response..."):
                try:
                    payload = {
                        "query": query,
                        "document_ids": selected_doc_ids,
                        "language": lang_param,
                        "mode": "chat"
                    }
                    resp = requests.post(f"{API_BASE_URL}/api/chat", json=payload, timeout=35)
                    
                    if resp.status_code == 200:
                        data = resp.json()
                        render_structured_answer(data)
                        st.session_state.messages.append({"role": "assistant", "content": data.get("answer", ""), "data": data})
                    else:
                        st.error(f"Error from API: {resp.text}")
                except Exception as e:
                    st.error(f"Failed to communicate with RAG backend: {str(e)}")
