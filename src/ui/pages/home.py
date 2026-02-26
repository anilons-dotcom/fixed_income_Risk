"""Home page."""

import streamlit as st


def render():
    """Render the home page."""
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 📈 Key Features")
        st.write("""
        - **Bond Portfolio Analytics**: Comprehensive risk metrics for EUR-denominated bonds
        - **Scenario Analysis**: Parallel/steepener/flattener shocks, credit spread shocks
        - **Interactive Reports**: Drill-down analysis by issuer, rating, country, sector, tenor
        - **AI-Powered Insights**: Natural language queries with RAG over regulatory documents
        - **Microsoft Integration**: SSO via Azure AD, SharePoint/OneDrive integration
        - **Real-time Risk**: DV01, PV01, duration, convexity, key-rate DV01
        """)
    
    with col2:
        st.markdown("### 🚀 Getting Started")
        st.write("""
        **1. Upload Portfolio**
        - Use the Portfolio page to upload your position data (CSV/Excel)
        
        **2. Configure Risk**
        - Set up yield curves and shock scenarios
        
        **3. Run Analysis**
        - Generate risk reports and scenario analyses
        
        **4. Ask Questions**
        - Use the AI Assistant to ask natural language questions
        """)
    
    st.markdown("---")
    
    # Quick statistics
    st.markdown("### 📊 Quick Statistics")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Portfolio Size", "€0M", delta=None)
    
    with col2:
        st.metric("Total DV01", "€0K", delta=None)
    
    with col3:
        st.metric("Avg Duration", "0.0 yrs", delta=None)
    
    with col4:
        st.metric("Positions", "0", delta=None)
    
    st.markdown("---")
    
    # Latest news / Updates
    st.markdown("### 📰 System Information")
    
    info_col1, info_col2 = st.columns(2)
    
    with info_col1:
        st.write("""
        **Supported Products:**
        - Fixed-rate bonds (EUR)
        - Vanilla interest rate swaps
        - Government and corporate bonds
        
        **Risk Metrics:**
        - Clean/Dirty price
        - Yield to maturity
        - Modified duration
        - DV01 (Dollar Value of 1bp)
        - Key-rate DV01
        - CS01 (Credit Spread 01)
        """)
    
    with info_col2:
        st.write("""
        **Market Conventions:**
        - Calendar: TARGET2
        - Day-count: ACT/365, ACT/360, 30E/360
        - Frequencies: Annual, Semi-Annual, Quarterly, Monthly
        - Currency: EUR
        
        **Data Sources:**
        - User-provided positions
        - Configurable yield curves
        - Market scenarios
        """)
