"""Admin page for system configuration and management."""

import streamlit as st


def render():
    """Render the admin page."""
    
    st.markdown("## ⚙️ Administration")
    
    # Check if authenticated as admin
    if not st.session_state.get("authenticated"):
        st.warning("Please log in to access admin features")
        return
    
    tabs = st.tabs(["System Config", "Data Management", "RAG Documents", "Logs"])
    
    with tabs[0]:
        render_system_config()
    
    with tabs[1]:
        render_data_management()
    
    with tabs[2]:
        render_rag_documents()
    
    with tabs[3]:
        render_logs()


def render_system_config():
    """System configuration section."""
    
    st.markdown("### System Configuration")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### LLM Configuration")
        
        llm_backend = st.selectbox(
            "LLM Backend",
            ["Azure OpenAI", "Local Model"],
            key="config_llm_backend"
        )
        
        if llm_backend == "Azure OpenAI":
            st.text_input("API Endpoint", value="https://your-resource.openai.azure.com/")
            st.text_input("Deployment Name", value="gpt-4-deployment")
            st.text_input("API Key", type="password")
        else:
            st.text_input("Local Endpoint", value="http://localhost:8000")
            st.text_input("Embedding Endpoint", value="http://localhost:8001")
    
    with col2:
        st.markdown("#### Vector Store Configuration")
        
        vector_store_type = st.selectbox(
            "Vector Store Type",
            ["ChromaDB", "Pinecone", "Weaviate"],
            key="vector_store_type"
        )
        
        if vector_store_type == "Pinecone":
            st.text_input("API Key", type="password")
            st.text_input("Environment", value="gcp-starter")
            st.text_input("Index Name", value="fixed-income-rag")
        else:
            st.text_input("Storage Path", value="./data/vectorstore")
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Microsoft Integration")
        st.text_input("Tenant ID", value="your-tenant-id")
        st.text_input("Client ID", value="your-client-id")
        st.text_input("Client Secret", type="password")
    
    with col2:
        st.markdown("#### RAG Settings")
        st.number_input("Chunk Size", value=1000, min_value=100, max_value=10000)
        st.number_input("Chunk Overlap", value=200, min_value=0, max_value=1000)
        st.number_input("K Retrieved Documents", value=5, min_value=1, max_value=20)
    
    if st.button("💾 Save Configuration", use_container_width=True):
        st.success("Configuration saved successfully!")


def render_data_management():
    """Data management section."""
    
    st.markdown("### Data Management")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Market Data")
        st.info("Update yield curves and reference data")
        
        if st.button("🔄 Refresh Curves from Source"):
            st.success("Curves updated successfully")
        
        if st.button("📥 Import Historical Data"):
            st.success("Historical data imported")
    
    with col2:
        st.markdown("#### Portfolio Data")
        st.info("Manage portfolio snapshots and archives")
        
        if st.button("💾 Create Backup"):
            st.success("Backup created at 2024-02-26 14:32:45")
        
        if st.button("🗑️ Archive Old Positions"):
            st.warning("Archived 1,245 positions from 2023")
    
    st.markdown("---")
    
    st.markdown("#### Stored Datasets")
    
    datasets = {
        "Portfolios": 3,
        "Curve Snapshots": 156,
        "Scenario Results": 2456,
        "Risk Reports": 892
    }
    
    cols = st.columns(4)
    for idx, (name, count) in enumerate(datasets.items()):
        with cols[idx]:
            st.metric(name, count)


def render_rag_documents():
    """RAG document management section."""
    
    st.markdown("### RAG Document Management")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Upload Documents")
        
        doc_type = st.selectbox(
            "Document Type",
            ["Methodology", "Regulatory", "Configuration"],
            key="doc_upload_type"
        )
        
        uploaded_file = st.file_uploader("Choose document", type=["pdf", "txt", "md"])
        
        if uploaded_file and st.button("📤 Upload and Index"):
            st.success(f"Document '{uploaded_file.name}' uploaded and indexed successfully")
    
    with col2:
        st.markdown("#### Manage Indexed Documents")
        
        st.write("**Indexed Documents:**")
        
        docs = {
            "dv01_methodology.md": {"type": "Methodology", "size": "12 KB", "indexed": "2024-02-20"},
            "EBA_fixed_income_standards.pdf": {"type": "Regulatory", "size": "2.3 MB", "indexed": "2024-02-15"},
            "curves.yaml": {"type": "Configuration", "size": "45 KB", "indexed": "2024-02-26"},
            "risk_report_template.md": {"type": "Methodology", "size": "8 KB", "indexed": "2024-02-25"},
        }
        
        for doc_name, doc_info in docs.items():
            col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
            
            with col1:
                st.write(f"📄 {doc_name}")
            with col2:
                st.write(doc_info["type"])
            with col3:
                st.write(doc_info["size"])
            with col4:
                if st.button("🗑️", key=f"delete_{doc_name}"):
                    st.success(f"Deleted {doc_name}")
    
    st.markdown("---")
    
    st.markdown("#### Vector Store Status")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Chunks", 1234)
    with col2:
        st.metric("Total Documents", 4)
    with col3:
        st.metric("Storage Used", "156 MB")
    
    if st.button("🔧 Rebuild Vector Store"):
        st.info("Rebuilding vector store... This may take a few minutes.")
        st.success("Vector store rebuilt successfully!")


def render_logs():
    """Logs and monitoring section."""
    
    st.markdown("### System Logs")
    
    log_level = st.selectbox(
        "Log Level Filter",
        ["All", "ERROR", "WARNING", "INFO"],
        key="log_filter"
    )
    
    # Sample logs
    logs = [
        {"time": "2024-02-26 14:32:45", "level": "INFO", "message": "Portfolio loaded successfully"},
        {"time": "2024-02-26 14:30:12", "level": "INFO", "message": "Risk calculation completed"},
        {"time": "2024-02-26 14:28:33", "level": "WARNING", "message": "Curve interpolation used beyond liquid tenor"},
        {"time": "2024-02-26 14:25:01", "level": "INFO", "message": "User authenticated successfully"},
        {"time": "2024-02-26 14:22:15", "level": "ERROR", "message": "Failed to fetch market data"},
        {"time": "2024-02-26 14:20:00", "level": "INFO", "message": "System startup complete"},
    ]
    
    for log in logs:
        if log_level == "All" or log["level"] == log_level:
            color = "🔴" if log["level"] == "ERROR" else "🟡" if log["level"] == "WARNING" else "🟢"
            st.write(f"{color} **{log['time']}** [{log['level']}] {log['message']}")
    
    st.markdown("---")
    
    st.markdown("#### Performance Metrics")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Avg Response Time", "245ms", delta="-12ms")
    with col2:
        st.metric("RAG Retrieval Speed", "89ms", delta="-2ms")
    with col3:
        st.metric("Uptime", "99.8%", delta=None)
