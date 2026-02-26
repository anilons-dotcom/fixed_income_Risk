# Comprehensive README for the European Fixed Income Risk System

## Overview

**European Fixed Income Risk System** is an open-source, AI-powered platform for analyzing and managing European fixed income portfolios. It combines traditional quantitative risk analytics with modern AI/RAG capabilities, Microsoft enterprise integration, and a user-friendly Streamlit interface.

### Key Features

- **Comprehensive Fixed Income Analytics**: Pricing and risk metrics for EUR-denominated bonds and vanilla interest rate swaps
- **Multi-dimensional Risk Reporting**: Analyze risk by issuer, rating, country, sector, and tenor
- **Scenario Analysis**: Parallel shifts, steepeners, flatteners, and credit spread shocks
- **AI-Enhanced Intelligence**: RAG-powered assistant for natural language questions about risk and compliance
- **Enterprise Integration**: Microsoft Azure AD SSO and SharePoint/OneDrive document access
- **Flexible LLM Support**: Use Azure OpenAI or run local open-source models
- **Production-Ready**: Type hints, comprehensive tests, Docker deployment, modular architecture

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Streamlit UI                             │
│  (Portfolio | Scenarios | Reports | AI Assistant | Admin)    │
└────────────────────┬────────────────────────────────────────┘
                     │
    ┌────────────────┼────────────────┬──────────────┐
    │                │                │              │
┌───▼─────┐  ┌──────▼───────┐  ┌─────▼──────┐  ┌───▼──────┐
│  Data   │  │  Risk Engine │  │  RAG       │  │  MS      │
│ Ingestion│  │ (FinancePy)  │  │ Pipeline   │  │ Integration
└─────────┘  └──────────────┘  └────────────┘  └──────────┘
    │                │                │              │
    └────────────────┴────────────────┴──────────────┘
                     │
         ┌───────────┴───────────┐
         │                       │
    ┌────▼────┐         ┌───────▼───────┐
    │ LLM     │         │ Vector Store  │
    │ (Azure  │         │ (ChromaDB/    │
    │ OpenAI  │         │  Pinecone)    │
    │ or      │         └───────────────┘
    │ Local)  │
    └─────────┘
```

## Project Structure

```
fixed_income_risk_system/
├── src/
│   ├── risk_engine/              # Pricing, valuation, risk analytics
│   │   ├── pricer.py             # Bond pricing, yield curves, metrics
│   │   ├── aggregator.py         # Portfolio-level risk aggregation
│   │   └── __init__.py
│   ├── data_ingestion/           # Data loading and preprocessing
│   │   ├── loader.py             # Portfolio and curve loaders
│   │   └── __init__.py
│   ├── rag_pipeline/             # RAG implementation
│   │   ├── pipeline.py           # Document ingestion and retrieval
│   │   └── __init__.py
│   ├── ms_integration/           # Microsoft integration
│   │   ├── auth.py               # Azure AD, Graph API, sessions
│   │   └── __init__.py
│   ├── ui/                       # Streamlit UI
│   │   ├── app.py                # Main application entry
│   │   ├── pages/
│   │   │   ├── home.py           # Home page
│   │   │   ├── portfolio.py      # Portfolio management
│   │   │   ├── scenarios.py      # Scenario configuration
│   │   │   ├── reports.py        # Risk reports
│   │   │   ├── assistant.py      # AI assistant
│   │   │   └── admin.py          # Admin panel
│   │   └── __init__.py
│   └── config.py                 # Configuration management
├── tests/                        # Unit and integration tests
│   ├── test_pricer.py
│   ├── test_data_ingestion.py
│   └── conftest.py
├── samples/                      # Sample data
│   ├── sample_portfolio.csv      # Sample bond portfolio
│   └── eur_ois_curve.csv         # Sample yield curve
├── config/                       # Configuration files
│   ├── curves.yaml               # Curve definitions
│   ├── shocks.yaml               # Shock scenarios
│   └── rating_buckets.yaml       # Rating and sector mappings
├── docs/                         # Documentation
├── Dockerfile                    # Docker container
├── docker-compose.yml            # Multi-container setup
├── .devcontainer/
│   └── devcontainer.json         # Dev container configuration
├── pyproject.toml                # Project metadata and dependencies
├── .env.example                  # Environment variables template
└── README.md                     # This file
```

## Getting Started

### Prerequisites

- Python 3.10+
- Docker and Docker Compose (optional, for containerized deployment)
- Microsoft Azure AD tenant (for SSO, optional)
- Azure OpenAI subscription (or local LLM setup)

### Installation

#### Option 1: Local Development

```bash
# Clone the repository
git clone https://github.com/yourusername/fixed-income-risk-system.git
cd fixed-income-risk-system

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -e ".[dev]"

# Copy environment template
cp .env.example .env

# Edit .env with your configuration
# - Azure OpenAI keys (or local LLM endpoint)
# - Microsoft tenant/client IDs (optional)
# - Vector store settings
```

#### Option 2: Docker Compose

```bash
# Clone repository
git clone https://github.com/yourusername/fixed-income-risk-system.git
cd fixed-income-risk-system

# Build and run
docker-compose up -d

# App available at http://localhost:8501
```

#### Option 3: Dev Container (VS Code)

```bash
# Open in VS Code, select "Reopen in Container"
# All dependencies automatically installed
# Streamlit, LLM service, and vector DB available
```

### Configuration

1. **Copy environment file**:
   ```bash
   cp .env.example .env
   ```

2. **Configure LLM Backend**:
   - **Azure OpenAI (Recommended)**:
     ```
     LLM_BACKEND=azure
     AZURE_OPENAI_API_KEY=your-key
     AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
     AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4-deployment
     ```
   
   - **Local Model**:
     ```
     LLM_BACKEND=local
     LOCAL_LLM_ENDPOINT=http://localhost:11434
     ```

3. **Microsoft Integration** (Optional):
   ```
   AZURE_TENANT_ID=your-tenant-id
   AZURE_CLIENT_ID=your-client-id
   AZURE_CLIENT_SECRET=your-secret
   ```

4. **Yield Curve Configuration**:
   Edit `config/curves.yaml` to adjust curve definitions and sources.

### Running the Application

```bash
# Start Streamlit app
streamlit run src/ui/app.py

# Access at http://localhost:8501
```

## Usage Guide

### 1. Portfolio Management

1. Go to **Portfolio** page
2. **Upload** a CSV/Excel file with positions:
   - Required columns: ISIN, issuer, coupon, maturity_date, notional, currency, position_type
   - Optional: rating, country, sector, market_price, credit_spread
3. View portfolio summary and drill-down by dimension

**Sample Portfolio Format**:
```csv
ISIN,issuer,coupon,maturity_date,notional,currency,position_type,rating,country
IT0005362552,Italian Ministry,2.00%,2032-02-26,1000000,EUR,bond,BBB+,Italy
DE0001141409,German Finance,1.50%,2033-07-21,1500000,EUR,bond,AAA,Germany
```

### 2. Scenario Analysis

1. Go to **Scenarios** page
2. **Configure scenario**:
   - Parallel shift: ±200bp
   - Steepener/Flattener: independent short/long shocks
   - Credit spread: by rating bucket
3. **Run scenario** to see portfolio P&L impact
4. **Save scenarios** for reuse and comparison

### 3. Risk Reports

1. Go to **Risk Reports** page
2. Select breakdown dimension:
   - Portfolio Summary (total DV01, duration, key-rate DV01)
   - By Issuer, Rating, Country, Sector, Tenor
3. View interactive charts and drill-down tables
4. Export reports (future feature)

### 4. AI Assistant

1. Go to **AI Assistant** page
2. Ask natural language questions:
   - Data queries: "Show BTP DV01 by rating"
   - Methodology: "Explain modified duration"
   - Regulatory: "What are EBA DV01 requirements?"
3. System retrieves relevant documents and generates answer
4. Review sources to understand answer basis

**Example Queries**:
- "What is my portfolio's 10-year key-rate DV01?"
- "Show Italian government bond exposure by rating"
- "Explain the difference between DV01 and duration"
- "What's the impact of a 50bp flattener shock on my positions?"

### 5. Administration

1. Go to **Admin** page (requires authentication)
2. **System Config**: Update LLM, vector store, Microsoft settings
3. **Data Management**: Refresh curves, archive old data, create backups
4. **RAG Documents**: Upload/manage regulatory docs and methodology guides
5. **Logs**: Monitor system performance and errors

## Risk Metrics Explained

### Standard Risk Measures

| Metric | Definition | Use Case |
|--------|-----------|----------|
| **Price** | Clean and dirty price | Current position value |
| **YTM** | Yield to maturity | Valuation, comparison |
| **Duration** | Modified duration (time-weighted) | Parallel shift sensitivity |
| **DV01** | $ value of 1bp yield shift | P&L impact quantification |
| **Convexity** | Curvature of price/yield curve | Non-linear risk assessment |
| **CS01** | Credit spread 01 | Credit risk for corporates |
| **Key-Rate DV01** | DV01 by curve tenor | Curve shape risk |

### Scenario Types

- **Parallel Shift**: Uniform yield change across all tenors
- **Steepener**: Short rates down, long rates up (curve gets steeper)
- **Flattener**: Short rates up, long rates down (curve flattens)
- **Credit Spread**: Spread widening by rating bucket

## Advanced Configuration

### Custom Yield Curves

Edit `config/curves.yaml`:

```yaml
custom_curve:
  name: "EURIBOR 3M + OIS"
  description: "Custom blended curve"
  components:
    - curve: eur_ois
      weight: 0.7
    - curve: euribor_3m
      weight: 0.3
    - spread_adjustment: 15  # basis points
```

### Custom Scenarios

Edit `config/shocks.yaml` to add new shock definitions:

```yaml
custom_shocks:
  - name: "Hawkish ECB"
    description: "50bp parallel + 25bp spread widening"
    parallel_shift: 50
    credit_spread_shock:
      bbb: 25
      a: 15
```

### Market Data Integration

Extend `src/data_ingestion/loader.py` to connect to:
- Bloomberg Terminal (via API)
- Refinitiv Eikon/Data Stream
- Quandl market data feeds
- Internal pricing systems

## Testing

```bash
# Run all tests
pytest tests/ -v

# Run specific test file
pytest tests/test_pricer.py -v

# Run with coverage
pytest tests/ --cov=src --cov-report=html

# Coverage report in htmlcov/index.html
```

### Test Coverage

- **test_pricer.py**: Bond pricing, curve building, risk metrics
- **test_data_ingestion.py**: Portfolio/curve loading, parsing
- *test_rag_pipeline.py* (future): Document retrieval, ranking
- *test_ms_integration.py* (future): Auth flows, API calls

## Deployment

### Docker Deployment

```bash
# Build image
docker build -t fixed-income-risk:latest .

# Run container
docker run -p 8501:8501 \
  -e AZURE_OPENAI_API_KEY=your-key \
  -e AZURE_OPENAI_ENDPOINT=https://... \
  -v ./config:/app/config \
  -v ./data:/app/data \
  fixed-income-risk:latest
```

### Kubernetes Deployment

Create `k8s/deployment.yaml`:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: fixed-income-risk
spec:
  replicas: 2
  selector:
    matchLabels:
      app: fixed-income-risk
  template:
    metadata:
      labels:
        app: fixed-income-risk
    spec:
      containers:
      - name: app
        image: fixed-income-risk:latest
        ports:
        - containerPort: 8501
        env:
        - name: AZURE_OPENAI_API_KEY
          valueFrom:
            secretKeyRef:
              name: openai-secret
              key: api-key
        volumeMounts:
        - name: config
          mountPath: /app/config
      volumes:
      - name: config
        configMap:
          name: fi-risk-config
```

## Extending the System

### Adding New Bond Types

1. Extend `BondInstrument` in `src/risk_engine/pricer.py`
2. Implement pricing logic in `BondPricer` class
3. Add risk metric calculations
4. Include in portfolio loader

Example - Callable bonds:

```python
@dataclass
class CallableBondInstrument(BondInstrument):
    call_date: date
    call_price: float
    call_schedule: List[Tuple[date, float]]

class CallableBondPricer(BondPricer):
    def price_callable_bond(self, bond: CallableBondInstrument, ...):
        # Use binomial tree or Black-Karasinski model
        pass
```

### Adding New Market Data Sources

Extend `src/data_ingestion/loader.py`:

```python
class BBGDataLoader(CurveDataLoader):
    def load_from_bbg(self, security_id: str):
        # Connect to Bloomberg API
        # Fetch historical data
        # Parse and return
        pass
```

### Custom Risk Metrics

Add to `src/risk_engine/pricer.py`:

```python
@dataclass
class RiskMetrics:
    # ... existing fields ...
    gearing: float = None  # Spread to curve
    effective_duration: float = None  # For bonds with embedded options
    oas: float = None  # Option-adjusted spread
```

## Regulatory Compliance

The system is designed to support:

- **EBA (European Banking Authority)**:
  - IRRBB (Interest Rate Risk in the Banking Book) reporting
  - DV01 and key-rate DV01 calculations
  - Scenario analysis per regulatory requirements

- **EIOPA (European Insurance and Occupational Pensions Authority)**:
  - Solvency II technical standards
  - Market risk capital requirements

- **ECB (European Central Bank)**:
  - TARGET2 calendar conventions
  - Collateral eligibility assessment

Configuration in `config/rating_buckets.yaml` and shock definitions in `config/shocks.yaml` align with regulatory expectations.

## RAG and LLM Integration

The system uses LangChain for RAG pipeline:

1. **Document Ingestion**: PDF, Markdown, text files
2. **Chunking**: Configurable chunk size and overlap
3. **Embedding**: Azure OpenAI or local embeddings
4. **Vector Store**: ChromaDB, Pinecone, or Weaviate
5. **Retrieval**: Hybrid (semantic + metadata filters)
6. **Generation**: Azure OpenAI GPT-4 or local LLM

### Ingesting Custom Documents

```python
from src.rag_pipeline import RAGPipeline, DocumentIngester

# Create pipeline
ingester = DocumentIngester(chunk_size=1000, chunk_overlap=200)

# Ingest documents
ingester.ingest_directory("./docs/regulations", document_type="regulation")
ingester.ingest_file("./docs/methodology.md", document_type="model-doc")

# Add to vector store and query
pipeline.add_documents(ingester.get_documents())
result = pipeline.query("What is the DV01 calculation methodology?")
```

## Microsoft Integration

### Azure AD Setup

1. Register application in Azure AD
2. Grant permissions:
   - `Graph.Read` (user profile)
   - `SharePoint.Read` (document access)
   - `OneDrive.Read` (config storage)
3. Configure redirect URI: `http://localhost:8501` (development)

### SharePoint Integration

Load risk configuration from SharePoint:

```python
from src.ms_integration import GraphAPIClient

client = GraphAPIClient(access_token)
files = await client.list_sharepoint_files(
    site_id="your-site-id",
    folder_path="/Shared Documents/Risk Config"
)
```

## Performance Optimization

### Curve Building

- Pre-compute curve points at application startup
- Cache discount factors for common tenors
- Use interpolation for arbitrary dates

### Portfolio Analysis

- Vectorize calculations using NumPy
- Batch process independent positions
- Parallelize scenario analysis across processors

### RAG Retrieval

- Index documents on startup
- Cache embedding results
- Use metadata filters to reduce search space

Example optimization:

```python
import numpy as np
from joblib import parallel_backend

# Vectorized scenario analysis
with parallel_backend("threading", n_jobs=4):
    pnl_results = joblib.Parallel()(
        joblib.delayed(scenario_pnl)(bond, scenario) 
        for bond, scenario in zip(bonds, scenarios)
    )
```

## Troubleshooting

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| "No module named 'financepy'" | FinancePy not installed | `pip install financepy` |
| "Azure OpenAI connection failed" | Invalid API key/endpoint | Check .env configuration |
| "Vector store empty" | Documents not ingested | Run RAG document upload |
| "Slow performance" | Large portfolio | Increase chunk batch size |
| "Missing yield curve point" | Extrapolation beyond data | Add more curve points |

### Logs

Check system logs in the Admin panel or file:

```bash
# View application logs
tail -f logs/app.log

# Debug mode
LOG_LEVEL=DEBUG streamlit run src/ui/app.py
```

## Contributing

Contributions welcome! Please:

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Make changes with tests and type hints
4. Submit pull request with description

### Code Standards

- Python 3.10+
- Type hints for all functions
- PEP 8 style (enforced by Black)
- Test coverage > 80%
- Docstrings for all modules and classes

## License

MIT License - See LICENSE file for details

## Citation

If you use this system in research or production, please cite:

```bibtex
@software{fixed_income_risk_2024,
  title={European Fixed Income AI Risk System},
  author={Your Name},
  year={2024},
  url={https://github.com/yourusername/fixed-income-risk-system}
}
```

## Support and Community

- **Issues**: [GitHub Issues](https://github.com/yourusername/fixed-income-risk-system/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/fixed-income-risk-system/discussions)
- **Email**: support@example.com
- **Documentation**: [Full Docs](https://fixed-income-risk-system.readthedocs.io)

## Roadmap

- [ ] Callable and convertible bonds
- [ ] Cross-currency swaps
- [ ] Options pricing and Greeks
- [ ] Real-time market data feeds
- [ ] Advanced portfolio optimization
- [ ] Machine learning models for spread prediction
- [ ] Web-based dashboarding (Plotly Dash)
- [ ] REST API for programmatic access
- [ ] Multi-currency risk reporting
- [ ] Historical scenario replay and backtesting

---

**Version**: 0.1.0  
**Last Updated**: February 26, 2024  
**Status**: Active Development
