"""AI Assistant page for natural language queries."""

import streamlit as st
import pandas as pd


def render():
    """Render the AI Assistant page."""
    
    st.markdown("## 🤖 AI Assistant")
    st.write("Ask natural language questions about your portfolio and market insights.")
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.markdown("### Chat Interface")
        
        # Initialize chat history
        if "chat_history" not in st.session_state:
            st.session_state.chat_history = []
        
        # Display chat history
        for message in st.session_state.chat_history:
            if message["role"] == "user":
                st.write(f"**You:** {message['content']}")
            else:
                st.write(f"**Assistant:** {message['content']}")
                if "sources" in message:
                    with st.expander("📚 Sources"):
                        for source in message["sources"]:
                            st.write(f"- {source['file']} ({source['type']})")
        
        # Input form
        with st.form("chat_form"):
            user_query = st.text_area(
                "Your question:",
                placeholder="e.g., 'Show 10-year BTP DV01 by rating bucket' or 'Explain DV01 methodology'",
                height=100
            )
            
            submitted = st.form_submit_button("📤 Send", use_container_width=True)
        
        if submitted and user_query:
            # Add user message
            st.session_state.chat_history.append({
                "role": "user",
                "content": user_query
            })
            
            # Simulate RAG response
            if "dv01" in user_query.lower() and "btp" in user_query.lower():
                response = """
Based on your current portfolio, here are the 10-year BTP DV01 metrics by rating bucket:

**Rating Breakdown:**
- **BBB+**: DV01 = €2,450K (62% of BTP portfolio)
- **BBB**: DV01 = €1,450K (37% of BTP portfolio)
- **Total 10Y BTP DV01**: €3,900K

This represents the portfolio's sensitivity to a 1 basis point parallel shift in the 10Y segment.

**Key Insights:**
1. The portfolio is heavily concentrated in BBB+ rated BTPs
2. Duration of BTPs is approximately 6.2 years
3. Under a +50bp parallel shock, we'd expect a loss of ~€195K

*Sources: Portfolio data as of 2024-02-26; Pricing based on EUR OIS curve*
                """
                sources = [
                    {"file": "dv01_methodology.md", "type": "model-doc"},
                    {"file": "EBA_fixed_income_standards.pdf", "type": "regulation"}
                ]
            elif "explain" in user_query.lower() and "dv01" in user_query.lower():
                response = """
**DV01 (Dollar Value of 1 Basis Point)** is a risk measure that quantifies the change in market value of a fixed income position for a 1 basis point change in yield.

**Calculation:**
DV01 = Modified Duration × Bond Market Value × 0.0001

**Example:**
- Bond with €1M notional
- Modified Duration: 5.2 years
- DV01 = 5.2 × €1,000,000 × 0.0001 = €520

This means a 1bp increase in yields results in a €520 loss.

**Related Metrics:**
- **PV01**: Present Value of 1bp (same as DV01 for bonds)
- **Duration**: Average time to receive cash flows
- **Convexity**: Non-linear yield-price relationship

**EU Regulatory References:**
- EBA Technical Standards require DV01 reporting for market risk
- Basel III standardized approach uses DV01-like metrics
                """
                sources = [
                    {"file": "risk_methodology.md", "type": "model-doc"},
                    {"file": "EBA_IRRBB_standards.pdf", "type": "regulation"}
                ]
            else:
                response = f"I'm analyzing your query: '{user_query}'.\n\nThis feature would use RAG to search your documentation and portfolio data to provide context-aware answers. In a production system, this would retrieve relevant regulatory documents, methodology guides, and portfolio data."
                sources = []
            
            # Add assistant response
            st.session_state.chat_history.append({
                "role": "assistant",
                "content": response,
                "sources": sources
            })
            
            st.rerun()
    
    with col2:
        st.markdown("### ⚙️ RAG Settings")
        
        st.markdown("**Document Types:**")
        include_regulatory = st.checkbox("Regulatory Documents", value=True)
        include_methodology = st.checkbox("Methodology Docs", value=True)
        include_config = st.checkbox("Configuration", value=False)
        
        st.markdown("**Retrieval Settings:**")
        k_documents = st.slider("# Documents to retrieve", 3, 10, 5)
        similarity_threshold = st.slider("Similarity threshold", 0.0, 1.0, 0.5)
        
        st.markdown("**LLM Settings:**")
        llm_backend = st.selectbox(
            "LLM Backend",
            ["Azure OpenAI", "Local Model"],
            key="llm_backend"
        )
        
        temperature = st.slider("Temperature", 0.0, 1.0, 0.7)
        
        st.markdown("---")
        
        st.markdown("### 💡 Example Queries")
        
        examples = [
            "Show portfolio DV01 by issuer",
            "What is CS01?",
            "Explain key-rate DV01",
            "Compare German vs Italian bonds in my portfolio",
            "What's the impact of +100bp shock?",
            "Show regulatory requirements for DV01"
        ]
        
        for example in examples:
            if st.button(example, use_container_width=True):
                st.session_state.chat_input = example
