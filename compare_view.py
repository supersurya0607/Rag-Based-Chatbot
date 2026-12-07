import streamlit as st
import requests
from frontend.components.document_selector import render_document_selector
from frontend.components.source_viewer import render_source_evidence

API_BASE_URL = "http://localhost:8000"

def render_compare_page():
    st.markdown("<h2 style='font-size:28px; font-weight:700; margin-bottom:4px;'>Compare documents</h2>", unsafe_allow_html=True)
    st.markdown("<p style='color:#94A3B8; font-size:15px; margin-top:0px; margin-bottom:20px;'>Find differences and similarities across PDFs.</p>", unsafe_allow_html=True)
    st.markdown("---")

    selected_doc_ids = render_document_selector(API_BASE_URL)

    if len(selected_doc_ids) < 2:
        st.info("Please select at least two documents from the sidebar to perform a comparison.")

    st.markdown("<br>", unsafe_allow_html=True)
    comparison_query = st.text_area(
        "Comparison question",
        placeholder="Compare key metrics, revenue, profit, or risk factors across these reports...",
        height=120
    )

    if st.button("Compare documents", type="primary", use_container_width=True):
        if not selected_doc_ids:
            st.error("Please select documents first.")
        elif not comparison_query.strip():
            st.warning("Please enter a comparison prompt.")
        else:
            with st.spinner("Extracting comparative evidence..."):
                try:
                    payload = {
                        "query": comparison_query,
                        "document_ids": selected_doc_ids,
                        "mode": "compare"
                    }
                    resp = requests.post(f"{API_BASE_URL}/api/chat", json=payload, timeout=45)
                    
                    if resp.status_code == 200:
                        data = resp.json()
                        answerable = data.get("answerable", False)
                        
                        if not answerable:
                            st.warning(data.get("answer"))
                        else:
                            st.markdown("<div style='background:#151C2B; border:1px solid #273244; border-radius:14px; padding:20px; margin-top:16px;'>", unsafe_allow_html=True)
                            st.markdown("#### Comparison summary")
                            st.markdown(data.get("answer", ""))

                            key_points = data.get("key_points", [])
                            if key_points:
                                st.markdown("<br>", unsafe_allow_html=True)
                                st.markdown("#### Key differences")
                                for kp in key_points:
                                    st.markdown(f"• {kp}")

                            sources = data.get("sources", [])
                            if sources:
                                render_source_evidence(sources)
                            st.markdown("</div>", unsafe_allow_html=True)
                    else:
                        st.error(f"Comparison request failed: {resp.text}")
                except Exception as e:
                    st.error(f"Error calling comparison API: {str(e)}")
