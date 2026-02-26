"""Risk scenarios page."""

import streamlit as st
import pandas as pd


def render():
    """Render the scenarios page."""
    
    st.markdown("## ⚡ Risk Scenarios")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.markdown("### Scenario Configuration")
        
        scenario_type = st.selectbox(
            "Scenario type",
            ["Parallel Shift", "Steepener", "Flattener", "Credit Spread"],
            key="scenario_type"
        )
        
        if scenario_type == "Parallel Shift":
            shock_bp = st.slider(
                "Yield shift (basis points)",
                min_value=-200,
                max_value=200,
                value=50,
                step=10,
                key="parallel_shock"
            )
        
        elif scenario_type == "Steepener":
            short_shock = st.slider(
                "Short end shock (bp)",
                min_value=-200,
                max_value=200,
                value=-50,
                step=10,
                key="short_shock"
            )
            long_shock = st.slider(
                "Long end shock (bp)",
                min_value=-200,
                max_value=200,
                value=50,
                step=10,
                key="long_shock"
            )
        
        elif scenario_type == "Flattener":
            short_shock = st.slider(
                "Short end shock (bp)",
                min_value=-200,
                max_value=200,
                value=50,
                step=10,
                key="short_shock_flat"
            )
            long_shock = st.slider(
                "Long end shock (bp)",
                min_value=-200,
                max_value=200,
                value=-50,
                step=10,
                key="long_shock_flat"
            )
        
        elif scenario_type == "Credit Spread":
            rating = st.selectbox(
                "Rating bucket",
                ["AAA", "AA", "A", "BBB", "BB", "B"],
                key="credit_rating"
            )
            cs_shock = st.slider(
                "Credit spread shock (bp)",
                min_value=-100,
                max_value=100,
                value=50,
                step=5,
                key="cs_shock"
            )
        
        st.markdown("---")
        
        if st.button("▶️ Run Scenario", key="run_scenario"):
            st.success(f"Running {scenario_type} scenario...")
    
    with col2:
        st.markdown("### Saved Scenarios")
        
        scenarios_df = pd.DataFrame({
            "Scenario": [
                "Parallel +50bp",
                "Parallel -50bp",
                "Steepener",
                "Flattener",
                "Credit Widening (BBB)"
            ],
            "Type": ["Parallel", "Parallel", "Steepener", "Flattener", "Credit Spread"],
            "P&L (€K)": ["-125.5", "145.2", "-87.3", "93.1", "-223.4"],
            "Modified Date": ["2024-02-20", "2024-02-20", "2024-02-19", "2024-02-18", "2024-02-17"]
        })
        
        st.dataframe(scenarios_df, use_container_width=True)
        
        st.markdown("### Scenario Comparison")
        
        comparison_data = pd.DataFrame({
            "Scenario": ["Parallel +50bp", "Parallel -50bp", "Steepener", "Flattener"],
            "Portfolio P&L": [-125.5, 145.2, -87.3, 93.1],
            "Max Position Loss": [-45.2, 52.1, -31.5, 35.8],
            "Min Position Gain": [-2.1, 8.3, -1.2, 2.5]
        })
        
        st.line_chart(comparison_data.set_index("Scenario"))
