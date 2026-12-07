import streamlit as st
from typing import List, Dict, Any

def render_source_evidence(sources: List[Dict[str, Any]]) -> None:
    """
    Displays supporting document citations and passage evidence.
    """
    if not sources:
        return

    st.markdown("<br>", unsafe_allow_html=True)
    with st.expander("Sources and citations", expanded=False):
        for idx, src in enumerate(sources, start=1):
            doc = src.get("document", "Unknown")
            page = src.get("page", "-")
            snippet = src.get("snippet", "")

            st.markdown(f"**{doc}** · Page **{page}**")
            if snippet:
                st.caption(f"\"{snippet}\"")
            st.markdown("<hr style='border-color: #273244; margin: 8px 0;'>", unsafe_allow_html=True)
