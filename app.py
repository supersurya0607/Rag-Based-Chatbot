import streamlit as st
from frontend.views.chat_view import render_chat_page
from frontend.views.documents_view import render_documents_page
from frontend.views.compare_view import render_compare_page

API_BASE_URL = "http://localhost:8000"

st.set_page_config(
    page_title="Multilingual RAG",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Phase 5 Premium SaaS Dark Theme & Design System
st.markdown("""
<style>
    /* Global Background & Reset */
    .stApp {
        background-color: #0B0F17 !important;
        color: #F8FAFC !important;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif !important;
    }
    
    /* Sidebar Styling */
    section[data-testid="stSidebar"] {
        background-color: #0F172A !important;
        border-right: 1px solid #273244 !important;
    }
    
    /* Responsive Main Container Max-Width */
    .main .block-container {
        max-width: 1150px !important;
        padding-top: 2rem !important;
        padding-bottom: 3rem !important;
    }

    /* Headings & Typography */
    h1, h2, h3, h4, h5, h6 {
        color: #F8FAFC !important;
        font-weight: 600 !important;
        letter-spacing: -0.02em !important;
    }
    p, span, label {
        color: #94A3B8;
    }

    /* Gradient Text Accent */
    .gradient-text {
        background: linear-gradient(135deg, #7C3AED 0%, #6366F1 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 700;
    }

    /* Sidebar Navigation Menu Styling */
    div[data-testid="stSidebar"] div[role="radiogroup"] > label {
        padding: 10px 14px !important;
        border-radius: 10px !important;
        margin-bottom: 4px !important;
        background-color: transparent !important;
        transition: all 0.2s ease !important;
    }
    div[data-testid="stSidebar"] div[role="radiogroup"] > label:hover {
        background-color: #1E293B !important;
        color: #F8FAFC !important;
    }
    div[data-testid="stSidebar"] div[role="radiogroup"] > label[data-checked="true"] {
        background: linear-gradient(135deg, #7C3AED 0%, #6366F1 100%) !important;
        color: #FFFFFF !important;
        box-shadow: 0 4px 12px rgba(124, 58, 237, 0.3) !important;
    }
    div[data-testid="stSidebar"] div[role="radiogroup"] > label[data-checked="true"] p {
        color: #FFFFFF !important;
        font-weight: 600 !important;
    }

    /* Neutral Dark Multiselect Tag Chips */
    span[data-baseweb="tag"] {
        background-color: #151C2B !important;
        border: 1px solid #273244 !important;
        border-radius: 6px !important;
        padding: 4px 8px !important;
    }
    span[data-baseweb="tag"] span {
        color: #F8FAFC !important;
        font-size: 13px !important;
    }
    span[data-baseweb="tag"] svg {
        fill: #94A3B8 !important;
    }

    /* Premium Cards & Elevate Containers */
    .premium-card {
        background-color: #151C2B;
        border: 1px solid #273244;
        border-radius: 14px;
        padding: 20px;
        margin-bottom: 16px;
        transition: border-color 0.2s ease, transform 0.15s ease;
    }
    .premium-card:hover {
        border-color: #3B485D;
    }

    /* Modern Upload Drag-and-Drop Area */
    div[data-testid="stFileUploader"] {
        background-color: #151C2B !important;
        border: 2px dashed #273244 !important;
        border-radius: 16px !important;
        padding: 18px !important;
        transition: border-color 0.2s ease !important;
    }
    div[data-testid="stFileUploader"]:hover {
        border-color: #7C3AED !important;
    }

    /* Inputs, Text Areas & Select Boxes */
    .stTextInput input, .stTextArea textarea, .stSelectbox select {
        background-color: #111827 !important;
        border: 1px solid #273244 !important;
        color: #F8FAFC !important;
        border-radius: 10px !important;
    }
    .stTextInput input:focus, .stTextArea textarea:focus {
        border-color: #7C3AED !important;
        box-shadow: 0 0 0 2px rgba(124, 58, 237, 0.2) !important;
    }

    /* Button System */
    .stButton button {
        border-radius: 10px !important;
        font-weight: 500 !important;
        border: 1px solid #273244 !important;
        background-color: #151C2B !important;
        color: #F8FAFC !important;
        transition: all 0.2s ease !important;
    }
    .stButton button:hover {
        background-color: #1E293B !important;
        border-color: #3B485D !important;
    }
    .stButton button[kind="primary"] {
        background: linear-gradient(135deg, #7C3AED 0%, #6366F1 100%) !important;
        color: #FFFFFF !important;
        border: none !important;
        box-shadow: 0 4px 12px rgba(124, 58, 237, 0.25) !important;
    }
    .stButton button[kind="primary"]:hover {
        box-shadow: 0 6px 16px rgba(124, 58, 237, 0.4) !important;
        transform: translateY(-1px);
    }

    /* Chat Messages & Assistant Cards */
    div[data-testid="stChatMessage"] {
        background-color: #151C2B !important;
        border: 1px solid #273244 !important;
        border-radius: 14px !important;
        padding: 16px !important;
        margin-bottom: 12px !important;
    }

    /* Remove Streamlit default header decoration bar */
    header[data-testid="stHeader"] {
        background: transparent !important;
    }
</style>
""", unsafe_allow_html=True)

# Sidebar Branding
st.sidebar.markdown("<h2 style='margin-bottom:0px; font-weight:700;'>Multilingual RAG</h2>", unsafe_allow_html=True)
st.sidebar.markdown("<p style='color:#94A3B8; margin-top:2px; font-size:13px; font-weight:400;'>AI Document Assistant</p>", unsafe_allow_html=True)
st.sidebar.markdown("---")

# Navigation Menu
page = st.sidebar.radio(
    label="Navigation",
    options=["Chat", "Documents", "Compare"],
    index=0,
    label_visibility="collapsed"
)

st.sidebar.markdown("---")

# Page Router
if page == "Chat":
    render_chat_page()
elif page == "Documents":
    render_documents_page()
elif page == "Compare":
    render_compare_page()
