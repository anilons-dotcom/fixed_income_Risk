"""Risk reports page."""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go


def render():
    """Render the risk reports page."""
    
    st.markdown("## 📊 Risk Reports")
    
    # Report type selector
    report_type = st.selectbox(
        "Select report type",
        [
            "Portfolio Summary",
            "By Issuer",
            "By Rating",
            "By Country",
            "By Sector",
            "By Tenor"
        ],
        key="report_type"
    )
    
    if report_type == "Portfolio Summary":
        render_portfolio_summary()
    elif report_type == "By Issuer":
        render_by_issuer()
    elif report_type == "By Rating":
        render_by_rating()
    elif report_type == "By Country":
        render_by_country()
    elif report_type == "By Sector":
        render_by_sector()
    elif report_type == "By Tenor":
        render_by_tenor()


def render_portfolio_summary():
    """Portfolio-level risk summary."""
    
    st.markdown("### Portfolio-Level Risk Metrics")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Notional", "€50,000K", delta=None)
    with col2:
        st.metric("Total DV01", "€12,534K", delta="-5.2% vs yesterday")
    with col3:
        st.metric("Avg Duration", "7.2 yrs", delta="+0.1 yrs")
    with col4:
        st.metric("Weighted Yield", "2.45%", delta="+5bp")
    
    # Key rate DV01 bucketing
    st.markdown("### Key-Rate DV01 Breakdown")
    
    kr_dv01_data = pd.DataFrame({
        "Tenor": ["1Y", "2Y", "5Y", "10Y", "30Y"],
        "DV01 (€K)": [456, 823, 2341, 5123, 3791]
    })
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        fig = go.Figure(
            data=[go.Bar(x=kr_dv01_data["Tenor"], y=kr_dv01_data["DV01 (€K)"])],
            layout=go.Layout(
                title="Key-Rate DV01 by Tenor",
                xaxis_title="Tenor",
                yaxis_title="DV01 (€K)"
            )
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.dataframe(kr_dv01_data, use_container_width=True)
    
    # Risk heatmap
    st.markdown("### Scenario Risk Heatmap")
    
    heatmap_data = [
        ["-2.5%", "-1.2%", "0.0%", "+1.1%", "+2.3%"],
        ["-3.1%", "-1.8%", "-0.2%", "+1.5%", "+3.0%"],
        ["-4.2%", "-2.5%", "-0.5%", "+2.0%", "+3.8%"],
    ]
    
    fig = go.Figure(
        data=go.Heatmap(
            z=heatmap_data,
            x=["Flattener", "Mid", "Parallel", "Steepener", "Extreme"],
            y=["Bull Flattening", "Neutral", "Bear Steepening"],
            colorscale="RdYlGn_r"
        ),
        layout=go.Layout(
            title="Portfolio P&L under Curve Scenarios (%)",
            xaxis_title="Curve Shift Type",
            yaxis_title="Magnitude"
        )
    )
    st.plotly_chart(fig, use_container_width=True)


def render_by_issuer():
    """Risk breakdown by issuer."""
    
    st.markdown("### Risk Metrics by Issuer")
    
    issuer_data = pd.DataFrame({
        "Issuer": ["Italian BTPs", "Spanish Bonos", "German Bunds", "Corporate A", "Corporate B"],
        "Notional (€K)": [15000, 12000, 18000, 4000, 1000],
        "DV01 (€K)": [2450, 1680, 1872, 680, 154],
        "Duration (yrs)": [6.2, 5.6, 5.2, 7.1, 3.8],
        "Avg Rating": ["BBB+", "BBB", "AAA", "BBB-", "B+"],
        "YTM": ["2.15%", "2.30%", "2.05%", "3.50%", "4.75%"]
    })
    
    st.dataframe(issuer_data, use_container_width=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Notional by Issuer")
        fig = go.Figure(
            data=[go.Pie(labels=issuer_data["Issuer"], values=issuer_data["Notional (€K)"])]
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("#### DV01 by Issuer")
        fig = go.Figure(
            data=[go.Bar(x=issuer_data["Issuer"], y=issuer_data["DV01 (€K)"])]
        )
        st.plotly_chart(fig, use_container_width=True)


def render_by_rating():
    """Risk breakdown by credit rating."""
    
    st.markdown("### Risk Metrics by Rating")
    
    rating_data = pd.DataFrame({
        "Rating": ["AAA", "AA", "A", "BBB", "BB", "B"],
        "Notional (€K)": [18000, 15200, 12000, 4000, 800, 0],
        "DV01 (€K)": [1872, 2050, 1980, 680, 154, 0],
        "Avg Duration": [5.2, 6.1, 6.5, 7.1, 6.2, 0],
        "Avg Spread (bp)": [0, 40, 75, 150, 300, 0]
    })
    
    rating_data = rating_data[rating_data["Notional (€K)"] > 0]
    
    st.dataframe(rating_data, use_container_width=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig = go.Figure(
            data=[go.Bar(x=rating_data["Rating"], y=rating_data["DV01 (€K)"], name="DV01")]
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        fig = go.Figure(
            data=[go.Scatter(x=rating_data["Rating"], y=rating_data["Avg Spread (bp)"], mode="lines+markers")]
        )
        st.plotly_chart(fig, use_container_width=True)


def render_by_country():
    """Risk breakdown by country."""
    
    st.markdown("### Risk Metrics by Country")
    
    country_data = pd.DataFrame({
        "Country": ["Italy", "Spain", "Germany", "France", "Netherlands"],
        "Notional (€K)": [15000, 12000, 18000, 4000, 1000],
        "DV01 (€K)": [2450, 1680, 1872, 680, 154],
        "Duration (yrs)": [6.2, 5.6, 5.2, 6.8, 5.4],
        "Exposure": ["Moderate", "Moderate", "Low", "Low", "Low"]
    })
    
    st.dataframe(country_data, use_container_width=True)
    
    fig = go.Figure(
        data=[go.Scattergeo(
            lon=country_data.index,
            lat=country_data["DV01 (€K)"],
            text=country_data["Country"],
            mode="markers",
            marker=dict(size=country_data["DV01 (€K)"] / 100)
        )]
    )
    st.plotly_chart(fig, use_container_width=True)


def render_by_sector():
    """Risk breakdown by sector."""
    
    st.markdown("### Risk Metrics by Sector")
    
    sector_data = pd.DataFrame({
        "Sector": ["Government", "Financial", "Industrial", "Utilities", "Consumer"],
        "Notional (€K)": [35000, 10000, 3000, 1500, 500],
        "DV01 (€K)": [4002, 2130, 1025, 255, 122],
        "Count": [15, 8, 5, 3, 2]
    })
    
    st.dataframe(sector_data, use_container_width=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig = go.Figure(
            data=[go.Pie(labels=sector_data["Sector"], values=sector_data["Notional (€K)"])]
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        fig = go.Figure(
            data=[go.Bar(x=sector_data["Sector"], y=sector_data["DV01 (€K)"])]
        )
        st.plotly_chart(fig, use_container_width=True)


def render_by_tenor():
    """Risk breakdown by tenor/maturity bucket."""
    
    st.markdown("### Risk Metrics by Tenor")
    
    tenor_data = pd.DataFrame({
        "Tenor Bucket": ["0-2Y", "2-5Y", "5-10Y", "10-30Y", "30Y+"],
        "Notional (€K)": [5000, 8000, 15000, 18000, 4000],
        "DV01 (€K)": [420, 960, 2310, 6540, 1304],
        "Avg Duration (yrs)": [1.2, 3.2, 7.1, 18.0, 35.0],
        "Position Count": [4, 6, 9, 12, 3]
    })
    
    st.dataframe(tenor_data, use_container_width=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig = go.Figure(
            data=[go.Bar(x=tenor_data["Tenor Bucket"], y=tenor_data["DV01 (€K)"])]
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        fig = go.Figure(
            data=[go.Scatter(x=tenor_data["Tenor Bucket"], y=tenor_data["Notional (€K)"], mode="lines+markers")]
        )
        st.plotly_chart(fig, use_container_width=True)
