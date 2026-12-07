import streamlit as st
import requests
from frontend.components.document_selector import render_document_selector
from frontend.components.answer_renderer import render_structured_answer

API_BASE_URL = "http://localhost:8000"

def render_chat_page():
    # Hero Section
    st.markdown("<h1 style='font-size:32px; font-weight:700; margin-bottom:4px;'><span class='gradient-text'>Ask your documents</span></h1>", unsafe_allow_html=True)
    st.markdown("<p style='color:#94A3B8; font-size:15px; margin-top:0px; margin-bottom:20px;'>Upload PDFs and get grounded, multilingual answers with citations.</p>", unsafe_allow_html=True)

    # Document Selector Sidebar Filter
    selected_doc_ids = render_document_selector(API_BASE_URL)

    # Sidebar Options: Response Language & Clear Chat
    st.sidebar.markdown("---")
    st.sidebar.markdown("<p style='color:#F8FAFC; font-weight:600; font-size:14px; margin-bottom:8px;'>Response language</p>", unsafe_allow_html=True)
    lang_choice = st.sidebar.selectbox(
        "Response language:",
        ["Auto-detect", "English", "Hindi", "Tamil", "Spanish", "French", "German"],
        label_visibility="collapsed"
    )
    lang_param = None if lang_choice == "Auto-detect" else lang_choice

    st.sidebar.markdown("---")
    if st.sidebar.button("Clear chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    # --- Upload PDF Section ---
    st.markdown("<p style='color:#F8FAFC; font-weight:600; font-size:16px; margin-bottom:8px;'>Upload PDF</p>", unsafe_allow_html=True)
    chat_uploaded_file = st.file_uploader(
        "Upload PDF file",
        type=["pdf"],
        accept_multiple_files=False,
        label_visibility="collapsed",
        key="chat_pdf_uploader_p5"
    )

    if chat_uploaded_file is not None:
        if "last_chat_uploaded" not in st.session_state or st.session_state.last_chat_uploaded != chat_uploaded_file.name:
            with st.status(f"Processing {chat_uploaded_file.name}...", expanded=True) as status:
                try:
                    files = {"file": (chat_uploaded_file.name, chat_uploaded_file.getvalue(), "application/pdf")}
                    resp = requests.post(f"{API_BASE_URL}/api/documents/upload", files=files, timeout=60)
                    if resp.status_code == 201:
                        status.update(label=f"{chat_uploaded_file.name} — Ready", state="complete", expanded=False)
                        st.session_state.last_chat_uploaded = chat_uploaded_file.name
                        st.rerun()
                    else:
                        status.update(label=f"Failed to process {chat_uploaded_file.name}", state="error")
                except Exception as e:
                    status.update(label=f"Upload error: {str(e)}", state="error")

    # Fetch Uploaded Documents
    existing_docs = []
    try:
        docs_resp = requests.get(f"{API_BASE_URL}/api/documents", timeout=5)
        if docs_resp.status_code == 200:
            existing_docs = docs_resp.json().get("documents", [])
    except Exception:
        pass

    # Display Uploaded Document Chips
    if existing_docs:
        st.markdown("<p style='color:#94A3B8; font-size:13px; font-weight:500; margin-top:12px; margin-bottom:6px;'>Uploaded documents</p>", unsafe_allow_html=True)
        chips_html = " ".join([
            f"<span style='background:#151C2B; border:1px solid #273244; border-radius:8px; padding:5px 12px; margin-right:8px; font-size:13px; color:#F8FAFC;'>{d['filename']} <span style='color:#22C55E; margin-left:4px;'>●</span></span>"
            for d in existing_docs
        ])
        st.markdown(chips_html, unsafe_allow_html=True)

    # Empty State Check (No PDFs uploaded)
    if not selected_doc_ids:
        st.markdown("<br><br>", unsafe_allow_html=True)
        st.markdown("<div style='text-align:center; padding:30px; background:#151C2B; border:1px solid #273244; border-radius:14px;'>"
                    "<h3 style='margin-bottom:6px;'>Start with a PDF</h3>"
                    "<p style='color:#94A3B8;'>Upload one or more documents above to ask questions in your language.</p>"
                    "</div>", unsafe_allow_html=True)
        
        if query := st.chat_input("Ask a question about your documents..."):
            st.warning("Please upload a PDF first.")
        return

    st.markdown("<hr style='border-color:#273244; margin: 24px 0;'>", unsafe_allow_html=True)

    # Suggested Question Cards (when no messages sent yet)
    if "messages" not in st.session_state:
        st.session_state.messages = []

    if not st.session_state.messages and existing_docs:
        st.markdown("<p style='color:#94A3B8; font-size:13px; font-weight:500; margin-bottom:8px;'>Try asking</p>", unsafe_allow_html=True)
        sug_col1, sug_col2, sug_col3 = st.columns(3)
        prompt_to_run = None
        with sug_col1:
            if st.button("Summarize this document", use_container_width=True):
                prompt_to_run = "Summarize the key points of this document."
        with sug_col2:
            if st.button("What are the key findings?", use_container_width=True):
                prompt_to_run = "What are the key findings and conclusions in this document?"
        with sug_col3:
            if st.button("Compare important metrics", use_container_width=True):
                prompt_to_run = "What are the main metrics, statistics, or figures mentioned?"

        if prompt_to_run:
            st.session_state.messages.append({"role": "user", "content": prompt_to_run})
            st.rerun()

    # Display Chat Conversation Messages
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            if msg["role"] == "user":
                st.write(msg["content"])
            else:
                render_structured_answer(msg["data"])

    # Input User Query
    if query := st.chat_input("Ask a question about your documents..."):
        st.session_state.messages.append({"role": "user", "content": query})
        with st.chat_message("user"):
            st.write(query)

        with st.chat_message("assistant"):
            with st.spinner("Retrieving evidence..."):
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
