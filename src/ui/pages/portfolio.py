"""Portfolio page for managing bond positions."""

import streamlit as st
import pandas as pd
from datetime import date
import logging

logger = logging.getLogger(__name__)


def render():
    """Render the portfolio management page."""
    
    st.markdown("## 📁 Portfolio Management")
    
    # Tabs
    tab1, tab2, tab3 = st.tabs(["📤 Upload", "📋 View", "⚙️ Configure"])
    
    with tab1:
        render_upload_section()
    
    with tab2:
        render_view_section()
    
    with tab3:
        render_config_section()


def render_upload_section():
    """Render portfolio upload section."""
    
    st.markdown("### Upload Portfolio File")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.info("""
        **Expected File Format:**
        - CSV or Excel (.xlsx) format
        - Required columns: ISIN, issuer, coupon, maturity_date, notional, currency, position_type
        - Optional columns: rating, country, sector, market_price, credit_spread
        """)
    
    with col2:
        uploaded_file = st.file_uploader(
            "Choose a portfolio file",
            type=["csv", "xlsx"],
            key="portfolio_upload"
        )
        
        if uploaded_file is not None:
            try:
                if uploaded_file.name.endswith(".csv"):
                    df = pd.read_csv(uploaded_file)
                else:
                    df = pd.read_excel(uploaded_file)
                
                st.session_state.portfolio_data = df
                st.success(f"✅ Loaded {len(df)} positions")
                
                # Show preview
                st.markdown("#### Preview")
                st.dataframe(df.head(10), use_container_width=True)
                
            except Exception as e:
                st.error(f"Error loading file: {e}")


def render_view_section():
    """Render portfolio view section."""
    
    st.markdown("### Portfolio Summary")
    
    if st.session_state.portfolio_data is None:
        st.info("No portfolio data loaded. Please upload a file first.")
        return
    
    df = st.session_state.portfolio_data
    
    # Display statistics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Positions", len(df))
    
    with col2:
        if "notional" in df.columns:
            total_notional = df["notional"].sum()
            st.metric("Total Notional", f"€{total_notional:,.0f}M")
    
    with col3:
        if "currency" in df.columns:
            st.metric("Currencies", df["currency"].nunique())
    
    with col4:
        if "rating" in df.columns:
            st.metric("Unique Ratings", df["rating"].nunique())
    
    st.markdown("#### Full Portfolio Table")
    st.dataframe(df, use_container_width=True)
    
    # Group by dimension
    st.markdown("#### Breakdown by Dimension")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if "issuer" in df.columns:
            issuer_summary = df.groupby("issuer")["notional"].sum().sort_values(ascending=False)
            st.markdown("**By Issuer:**")
            st.bar_chart(issuer_summary.head(10))
    
    with col2:
        if "rating" in df.columns:
            rating_summary = df.groupby("rating")["notional"].sum().sort_values(ascending=False)
            st.markdown("**By Rating:**")
            st.bar_chart(rating_summary)


def render_config_section():
    """Render portfolio configuration section."""
    
    st.markdown("### Portfolio Configuration")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Settlement Date")
        settlement_date = st.date_input(
            "Select settlement date",
            value=date.today(),
            key="settlement_date"
        )
    
    with col2:
        st.markdown("#### Curve Configuration")
        curve_type = st.selectbox(
            "Select yield curve",
            ["EUR OIS", "EURIBOR 3M", "EURIBOR 6M"],
            key="curve_type"
        )
    
    st.markdown("#### Default Bond Parameters")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        day_count = st.selectbox(
            "Day count convention",
            ["ACT/365", "ACT/360", "30E/360"],
            key="day_count"
        )
    
    with col2:
        frequency = st.selectbox(
            "Coupon frequency",
            ["Annual", "Semi-Annual", "Quarterly", "Monthly"],
            key="frequency"
        )
    
    with col3:
        currency = st.selectbox(
            "Currency",
            ["EUR", "USD", "GBP"],
            key="currency"
        )
    
    if st.button("💾 Save Configuration"):
        st.success("Configuration saved!")
