# Fixed Income Risk System - File Index

## Quick Navigation

### 📍 Start Here
- **[QUICKSTART.md](QUICKSTART.md)** - Get running in 5 minutes
- **[README_COMPREHENSIVE.md](README_COMPREHENSIVE.md)** - Full documentation (1500+ lines)
- **[COMPLETION_SUMMARY.md](COMPLETION_SUMMARY.md)** - What was built and why

### 🏗️ Core System

#### Configuration
- **[src/config.py](src/config.py)** - Pydantic-based configuration management
- **[src/utils.py](src/utils.py)** - Utility functions
- **[.env.example](.env.example)** - Environment variables template

#### Risk Engine (src/risk_engine/)
- **[pricer.py](src/risk_engine/pricer.py)** - Bond pricing, yield curves, risk metrics
  - `BondInstrument`, `YieldCurve`, `BondPricer`
  - Pricing: clean price, dirty price, YTM, duration, convexity
  - Risk: DV01, PV01, CS01, key-rate DV01
  - Scenarios: parallel shifts, steepeners, flatteners, credit spreads
  
- **[aggregator.py](src/risk_engine/aggregator.py)** - Portfolio risk aggregation
  - `PortfolioRiskAggregator`, `PortfolioRiskSummary`
  - Aggregate by: issuer, rating, country, sector, tenor bucket
  - Scenario analysis at portfolio level

#### Data Ingestion (src/data_ingestion/)
- **[loader.py](src/data_ingestion/loader.py)** - Data loading
  - `PortfolioLoader`: CSV/Excel portfolio loading
  - `CurveDataLoader`: Yield curve loading and curve building
  - Supports: deposits, futures, swaps market instruments

#### RAG Pipeline (src/rag_pipeline/)
- **[pipeline.py](src/rag_pipeline/pipeline.py)** - Document ingestion and retrieval
  - `DocumentIngester`: Load PDF, TXT, Markdown files
  - `RAGPipeline`: Vector search, hybrid retrieval, LLM integration
  - `RetrievedDocument`: Response with sources

#### Microsoft Integration (src/ms_integration/)
- **[auth.py](src/ms_integration/auth.py)** - Azure AD and Graph API
  - `AzureADAuth`: OAuth2/OpenID Connect flows
  - `GraphAPIClient`: SharePoint, OneDrive, user profile access
  - `SessionManager`: User session management and token refresh

#### Streamlit UI (src/ui/)
- **[app.py](src/ui/app.py)** - Main Streamlit application

**Pages** (src/ui/pages/):
- **[home.py](src/ui/pages/home.py)** - Welcome and feature overview
- **[portfolio.py](src/ui/pages/portfolio.py)** - Portfolio upload and management
- **[scenarios.py](src/ui/pages/scenarios.py)** - Scenario configuration and comparison
- **[reports.py](src/ui/pages/reports.py)** - Risk reporting dashboard
- **[assistant.py](src/ui/pages/assistant.py)** - AI assistant with RAG
- **[admin.py](src/ui/pages/admin.py)** - System admin and configuration

### 🧪 Testing

- **[tests/test_pricer.py](tests/test_pricer.py)** - Bond pricing and risk metric tests
  - 15+ test cases covering pricing, curves, risk calculations
  - Fixtures for sample bonds and curves
  
- **[tests/test_data_ingestion.py](tests/test_data_ingestion.py)** - Data loading tests
  - Portfolio and curve loader tests
  - Tenor parsing and conversion tests
  
- **[tests/conftest.py](tests/conftest.py)** - Pytest configuration and fixtures

### 📊 Sample Data

- **[samples/sample_portfolio.csv](samples/sample_portfolio.csv)** - 14 EUR bonds
  - Governments: Italy, Germany, Spain, France, Netherlands, Belgium, Austria
  - Corporates: Banks, industrial, consumer
  - Ratings: AAA to B+
  - Total: ~€7.4M notional
  
- **[samples/eur_ois_curve.csv](samples/eur_ois_curve.csv)** - EUR OIS yield curve
  - 11 tenor points from 3M to 30Y
  - Rates from 2.65% to 3.50%

### ⚙️ Configuration Files

- **[config/curves.yaml](config/curves.yaml)** - Yield curve definitions
  - EUR OIS, EURIBOR 3M/6M curves
  - Curve metadata and data sources
  
- **[config/shocks.yaml](config/shocks.yaml)** - Shock scenario definitions
  - Parallel shifts (±25bp, ±50bp, ±100bp)
  - Steepeners and flatteners
  - Credit spread shocks by rating bucket
  
- **[config/rating_buckets.yaml](config/rating_buckets.yaml)** - Ratings, sectors, countries
  - Rating definitions and colors
  - Sector mappings
  - Country-specific adjustments

### 🐳 Deployment

- **[Dockerfile](Dockerfile)** - Production container image
  - Python 3.11 slim base
  - All dependencies installed
  - Streamlit exposed on port 8501
  - Health check included
  
- **[docker-compose.yml](docker-compose.yml)** - Multi-service orchestration
  - Streamlit app
  - Optional: Local LLM service (Ollama)
  - Optional: Vector DB (Chroma)
  - Named volumes for persistence
  
- **[.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)** - VS Code dev container
  - Python 3.11 environment
  - Pre-configured extensions
  - Auto-install dependencies

### 📦 Project Configuration

- **[pyproject.toml](pyproject.toml)** - Python project metadata
  - Dependencies (FinancePy, LangChain, Streamlit, Azure libs, etc.)
  - Dev dependencies (pytest, black, mypy, etc.)
  - Configuration for black, isort, mypy, pytest
  - Project metadata and URLs

- **[run.py](run.py)** - Entry point script
  - Commands: `app`, `test`, `lint`
  - Streamlit launcher
  - Test runner with coverage
  - Code quality checker

### 📚 Documentation

- **[README.md](README.md)** - Project overview and badges
- **[README_COMPREHENSIVE.md](README_COMPREHENSIVE.md)** - Full documentation (1500+ lines)
  - Architecture and design
  - Installation and setup
  - Usage guide for all features
  - Risk metrics explained
  - Advanced configuration
  - Deployment options
  - Extension examples
  - Troubleshooting
  
- **[QUICKSTART.md](QUICKSTART.md)** - 5-minute quick start
- **[COMPLETION_SUMMARY.md](COMPLETION_SUMMARY.md)** - What was delivered

---

## File Statistics

| Category | Count | Examples |
|----------|-------|----------|
| Python Modules | 15+ | pricer.py, pipeline.py, auth.py, etc. |
| Streamlit Pages | 6 | home, portfolio, scenarios, reports, assistant, admin |
| Test Files | 3 | test_pricer.py, test_data_ingestion.py, conftest.py |
| Configuration Files | 3 | curves.yaml, shocks.yaml, rating_buckets.yaml |
| Docker Files | 3 | Dockerfile, docker-compose.yml, devcontainer.json |
| Documentation | 4 | README, QUICKSTART, COMPREHENSIVE, SUMMARY |
| Sample Data | 2 | sample_portfolio.csv, eur_ois_curve.csv |
| **Total** | **36+** | Complete project ready to deploy |

---

## Key Classes & Functions

### Bond Pricing (src/risk_engine/pricer.py)
```python
class BondInstrument          # Bond instrument definition
class YieldCurve              # Yield curve with discount factors
class BondPricer              # Main pricing engine
class RiskMetrics             # Risk metric container
class ScenarioPandL           # Scenario P&L result
```

### Portfolio Aggregation (src/risk_engine/aggregator.py)
```python
class PortfolioRiskAggregator  # Aggregate portfolio risk
class PortfolioRiskSummary    # Summary by multiple dimensions
class RiskBucketSummary       # Risk metrics for each bucket
```

### Data Loading (src/data_ingestion/loader.py)
```python
class PortfolioLoader         # Load positions from CSV/Excel
class CurveDataLoader         # Load and build yield curves
```

### RAG Pipeline (src/rag_pipeline/pipeline.py)
```python
class DocumentIngester        # Ingest and chunk documents
class RAGPipeline            # Main RAG orchestration
class RetrievedDocument      # Retrieved document with metadata
```

### Microsoft Integration (src/ms_integration/auth.py)
```python
class AzureADAuth            # Azure AD authentication
class GraphAPIClient         # Microsoft Graph API client
class SessionManager         # User session management
```

---

## How to Use This Index

1. **For Quick Start**: Read [QUICKSTART.md](QUICKSTART.md) - 5 minutes to running
2. **For Full Understanding**: Read [README_COMPREHENSIVE.md](README_COMPREHENSIVE.md)
3. **For What Was Built**: Read [COMPLETION_SUMMARY.md](COMPLETION_SUMMARY.md)
4. **For Specific Features**:
   - **Bond Pricing**: [src/risk_engine/pricer.py](src/risk_engine/pricer.py)
   - **Data Loading**: [src/data_ingestion/loader.py](src/data_ingestion/loader.py)
   - **RAG/AI**: [src/rag_pipeline/pipeline.py](src/rag_pipeline/pipeline.py)
   - **Microsoft**: [src/ms_integration/auth.py](src/ms_integration/auth.py)
   - **UI**: [src/ui/app.py](src/ui/app.py) + pages
5. **For Testing**: [tests/test_pricer.py](tests/test_pricer.py) and [tests/test_data_ingestion.py](tests/test_data_ingestion.py)
6. **For Deployment**: [Dockerfile](Dockerfile) and [docker-compose.yml](docker-compose.yml)

---

**Status**: ✅ Complete - All components implemented and documented

**Next Steps**:
1. Clone the repository
2. Follow [QUICKSTART.md](QUICKSTART.md)
3. Explore each module
4. Run tests: `pytest tests/ -v`
5. Start the app: `streamlit run src/ui/app.py`

Happy analyzing! 📊
