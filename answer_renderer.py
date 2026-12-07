import streamlit as st
from typing import Dict, Any
from frontend.components.source_viewer import render_source_evidence

def render_structured_answer(response_data: Dict[str, Any]) -> None:
    """
    Renders structured JSON response inside a clean card layout.
    """
    answerable = response_data.get("answerable", False)
    answer = response_data.get("answer", "")
    key_points = response_data.get("key_points", [])
    sources = response_data.get("sources", [])
    evidence_strength = response_data.get("evidence_strength", "none")
    language = response_data.get("language", "en")

    if not answerable:
        st.warning(answer)
        return

    # Metadata Badges
    col1, col2, col3 = st.columns(3)
    with col1:
        st.caption(f"Language: **{language.upper()}**")
    with col2:
        badge_color = "green" if evidence_strength == "high" else "orange" if evidence_strength == "medium" else "red"
        st.caption(f"Evidence: :{badge_color}[**{evidence_strength.upper()}**]")
    with col3:
        st.caption(f"Sources: **{len(sources)} page(s)**")

    st.markdown("<hr style='border-color: #273244; margin: 12px 0;'>", unsafe_allow_html=True)

    # Main Response
    st.markdown("<p style='color:#94A3B8; font-size:12px; font-weight:600; text-transform:uppercase; letter-spacing:0.05em; margin-bottom:4px;'>Answer</p>", unsafe_allow_html=True)
    st.markdown(answer)

    # Bulleted Key Points
    if key_points:
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("<p style='color:#94A3B8; font-size:12px; font-weight:600; text-transform:uppercase; letter-spacing:0.05em; margin-bottom:4px;'>Key points</p>", unsafe_allow_html=True)
        for point in key_points:
            st.markdown(f"• {point}")

    # Citations Panel
    render_source_evidence(sources)
