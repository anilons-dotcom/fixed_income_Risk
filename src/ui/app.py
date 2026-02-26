"""Main Streamlit application entry point."""

import streamlit as st
from pathlib import Path
import logging
from datetime import date

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Page configuration
st.set_page_config(
    page_title="European Fixed Income Risk System",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS
st.markdown("""
    <style>
    .main {
        padding: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 5px;
        margin: 10px 0;
    }
    </style>
    """, unsafe_allow_html=True)

# App title
st.title("🏛️ European Fixed Income Risk System")
st.markdown("""
A comprehensive AI-powered risk analytics platform for European fixed income portfolios.
Leveraging market data, RAG-enhanced intelligence, and advanced risk models.
""")

# Initialize session state
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
    st.session_state.user_id = None
    st.session_state.portfolio_data = None
    st.session_state.risk_metrics = None

# Sidebar navigation
st.sidebar.markdown("## Navigation")

pages = {
    "🏠 Home": "home",
    "📁 Portfolio": "portfolio",
    "⚡ Scenarios": "scenarios",
    "📊 Risk Reports": "reports",
    "🤖 AI Assistant": "assistant",
    "⚙️ Admin": "admin",
}

selected_page = st.sidebar.radio("Select a page:", list(pages.keys()))

# Authentication stub
st.sidebar.markdown("---")
st.sidebar.markdown("## Authentication")

if st.sidebar.button("🔐 Login with Microsoft"):
    st.session_state.authenticated = True
    st.session_state.user_id = "demo_user@example.com"
    st.success("✅ Logged in successfully!")

if st.session_state.authenticated:
    st.sidebar.write(f"👤 Logged in as: {st.session_state.user_id}")
    if st.sidebar.button("🚪 Logout"):
        st.session_state.authenticated = False
        st.session_state.user_id = None
        st.info("Logged out successfully.")

# Route to selected page
if selected_page == "🏠 Home":
    from pages import home
    home.render()
elif selected_page == "📁 Portfolio":
    from pages import portfolio
    portfolio.render()
elif selected_page == "⚡ Scenarios":
    from pages import scenarios
    scenarios.render()
elif selected_page == "📊 Risk Reports":
    from pages import reports
    reports.render()
elif selected_page == "🤖 AI Assistant":
    from pages import assistant
    assistant.render()
elif selected_page == "⚙️ Admin":
    from pages import admin
    admin.render()

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #999;'>
    <p>European Fixed Income Risk System | Open Source | v0.1.0</p>
    <p><a href='https://github.com/yourusername/fixed-income-risk-system'>GitHub</a> | 
       <a href='#'>Documentation</a> | 
       <a href='#'>Issues</a></p>
</div>
""", unsafe_allow_html=True)
