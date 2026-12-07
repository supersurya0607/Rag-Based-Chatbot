import streamlit as st
import requests
from typing import List, Dict, Any

def render_document_selector(api_base_url: str) -> List[str]:
    """
    Renders clean document selection component under 'Search in' heading.
    Defaults to selecting all available uploaded documents.
    """
    st.sidebar.markdown("<p style='color:#F8FAFC; font-weight:600; font-size:14px; margin-bottom:8px;'>Search in</p>", unsafe_allow_html=True)
    
    try:
        response = requests.get(f"{api_base_url}/api/documents", timeout=5)
        if response.status_code == 200:
            data = response.json()
            documents = data.get("documents", [])
            
            if not documents:
                st.sidebar.caption("No documents available")
                return []
                
            doc_options = {f"{doc['filename']}": doc['document_id'] for doc in documents}
            
            # Automatically select all uploaded PDFs by default
            selected_names = st.sidebar.multiselect(
                "Select documents:",
                options=list(doc_options.keys()),
                default=list(doc_options.keys()),
                label_visibility="collapsed"
            )
            
            selected_ids = [doc_options[name] for name in selected_names]
            return selected_ids
        else:
            st.sidebar.caption("Service unavailable")
            return []
    except Exception:
        st.sidebar.caption("Service unavailable")
        return []
