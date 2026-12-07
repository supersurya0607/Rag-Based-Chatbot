import streamlit as st
import requests

API_BASE_URL = "http://localhost:8000"

def render_documents_page():
    st.markdown("<h2 style='font-size:28px; font-weight:700; margin-bottom:4px;'>Documents</h2>", unsafe_allow_html=True)
    st.markdown("<p style='color:#94A3B8; font-size:15px; margin-top:0px; margin-bottom:20px;'>Manage the files available to your assistant.</p>", unsafe_allow_html=True)
    st.markdown("---")

    # 1. PDF Upload Section
    st.markdown("<p style='color:#F8FAFC; font-weight:600; font-size:16px; margin-bottom:8px;'>Upload PDF</p>", unsafe_allow_html=True)
    uploaded_file = st.file_uploader(
        "Upload PDF",
        type=["pdf"],
        accept_multiple_files=False,
        label_visibility="collapsed",
        key="documents_page_uploader_p5"
    )

    if uploaded_file is not None:
        if st.button("Upload document", type="primary", use_container_width=True):
            with st.spinner("Processing PDF..."):
                try:
                    files = {"file": (uploaded_file.name, uploaded_file.getvalue(), "application/pdf")}
                    resp = requests.post(f"{API_BASE_URL}/api/documents/upload", files=files, timeout=60)
                    if resp.status_code == 201:
                        st.success(f"Uploaded **{uploaded_file.name}** successfully.")
                        st.rerun()
                    else:
                        st.error(f"Upload failed: {resp.json().get('detail', 'Unknown error')}")
                except Exception as e:
                    st.error(f"Error communicating with backend API: {str(e)}")

    st.markdown("<hr style='border-color:#273244; margin: 24px 0;'>", unsafe_allow_html=True)

    # 2. Uploaded Documents List
    st.markdown("<p style='color:#F8FAFC; font-weight:600; font-size:18px; margin-bottom:12px;'>Your documents</p>", unsafe_allow_html=True)
    try:
        resp = requests.get(f"{API_BASE_URL}/api/documents", timeout=5)
        if resp.status_code == 200:
            docs = resp.json().get("documents", [])
            if not docs:
                st.markdown("<div style='padding:24px; background:#151C2B; border:1px solid #273244; border-radius:12px; text-align:center; color:#94A3B8;'>"
                            "No documents uploaded yet.<br><br>Upload a PDF above to get started."
                            "</div>", unsafe_allow_html=True)
            else:
                for d in docs:
                    st.markdown("<div style='background:#151C2B; border:1px solid #273244; border-radius:12px; padding:16px; margin-bottom:12px;'>", unsafe_allow_html=True)
                    col1, col2, col3 = st.columns([4, 2, 2])
                    with col1:
                        st.markdown(f"**{d['filename']}**")
                        st.caption(f"{d['total_pages']} pages · {round(d['file_size'] / 1024, 1)} KB")
                    with col2:
                        st.markdown("<span style='color:#22C55E; font-size:13px; font-weight:500;'>● Ready</span>", unsafe_allow_html=True)
                    with col3:
                        if st.button("Delete", key=f"del_doc_{d['document_id']}"):
                            del_resp = requests.delete(f"{API_BASE_URL}/api/documents/{d['document_id']}", timeout=10)
                            if del_resp.status_code == 200:
                                st.success(f"Deleted {d['filename']}")
                                st.rerun()
                            else:
                                st.error("Failed to delete document.")
                    st.markdown("</div>", unsafe_allow_html=True)
        else:
            st.error("Could not fetch document list from backend API.")
    except Exception as e:
        st.warning(f"Backend API connection error: {str(e)}")
