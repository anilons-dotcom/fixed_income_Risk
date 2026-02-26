# Quick Start Guide

## 5-Minute Setup

### 1. Prerequisites
```bash
# Ensure you have Python 3.10+
python --version

# Clone repository
git clone https://github.com/yourusername/fixed-income-risk-system.git
cd fixed-income-risk-system
```

### 2. Install & Configure
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -e "."

# Copy and edit environment file
cp .env.example .env
# Edit .env with your Azure OpenAI credentials or local LLM endpoint
```

### 3. Run the Application
```bash
# Option A: Direct Streamlit
streamlit run src/ui/app.py

# Option B: Using run script
python run.py app

# Option C: Docker Compose
docker-compose up -d
```

Open browser to **http://localhost:8501**

## First Steps in the App

### Step 1: Upload Portfolio
1. Go to **Portfolio** page
2. Click "Upload Portfolio File"
3. Use sample: `samples/sample_portfolio.csv`
4. See 14 sample EUR bonds loaded

### Step 2: View Risk
1. Go to **Risk Reports** page
2. Select "Portfolio Summary"
3. See total DV01, duration, key-rate DV01
4. View key-rate DV01 breakdown by tenor

### Step 3: Run Scenarios
1. Go to **Scenarios** page
2. Select "Parallel Shift" scenario
3. Set to +50bp
4. Click "Run Scenario"
5. See portfolio P&L impact

### Step 4: Ask AI Questions
1. Go to **AI Assistant** page
2. Try: "Show BTP DV01 by rating bucket"
3. System retrieves data and generates answer
4. Review sources for transparency

## Command Reference

```bash
# Run tests
pytest tests/ -v
python run.py test

# Code quality checks
python run.py lint

# View test coverage
pytest tests/ --cov=src --cov-report=html
open htmlcov/index.html

# Docker operations
docker-compose up -d          # Start
docker-compose down           # Stop
docker-compose logs -f app    # View logs

# Development
pip install -e ".[dev]"      # Install dev dependencies
black src tests               # Format code
isort src tests               # Sort imports
```

## Configuration Reference

### Key Environment Variables
```bash
# LLM Backend
LLM_BACKEND=azure                    # or 'local'
AZURE_OPENAI_API_KEY=your-key
AZURE_OPENAI_ENDPOINT=https://...
AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4

# Or for local model
LOCAL_LLM_ENDPOINT=http://localhost:11434

# Vector Store
VECTOR_STORE_TYPE=chromadb          # or 'pinecone'
VECTOR_STORE_PATH=./data/vectorstore

# Microsoft Integration
AZURE_TENANT_ID=your-tenant-id
AZURE_CLIENT_ID=your-client-id
AZURE_CLIENT_SECRET=your-secret

# Application
LOG_LEVEL=INFO
ENVIRONMENT=development
DEBUG=false
```

### Configuration Files
- **curves.yaml**: Yield curve definitions (EUR OIS, EURIBOR, etc.)
- **shocks.yaml**: Shock scenarios (parallel, steepener, credit spreads)
- **rating_buckets.yaml**: Credit ratings, sectors, countries

## Sample Data

### Portfolio (sample_portfolio.csv)
- 14 EUR-denominated bonds
- Mix of government (Italy, Germany, Spain, France, etc.) and corporate bonds
- Ratings from AAA to B+
- Total notional: ~€7.4M

### Yield Curve (eur_ois_curve.csv)
- EUR OIS curve
- Tenors from 3M to 30Y
- Rates from 2.65% to 3.50%

## Key Features to Try

### 1. **Multi-dimensional Risk Reporting**
- Portfolio → Reports → By Issuer/Rating/Country/Sector/Tenor
- See how risk concentrates

### 2. **Scenario Comparison**
- Scenarios page
- Create multiple shocks (parallel, steepener, credit widening)
- Compare P&L impacts

### 3. **AI-Powered Insights**
- AI Assistant page
- Ask natural language questions
- Get answers grounded in data and documents

### 4. **Admin Panel**
- Upload regulatory documents for RAG
- Configure system settings
- Monitor logs and performance

## Troubleshooting

### "ModuleNotFoundError: No module named 'financepy'"
```bash
pip install financepy
```

### "Azure OpenAI connection failed"
1. Check API key in .env
2. Verify endpoint URL format
3. Ensure correct deployment name

### "Port 8501 already in use"
```bash
streamlit run src/ui/app.py --server.port=8502
```

### "Vector store not found"
```bash
# Documents ingested on first run
# Or manually in Admin → RAG Documents
```

## Next Steps

1. **Connect real data**: Replace sample portfolio with your positions
2. **Integrate your curves**: Load from Bloomberg, Refinitiv, or internal systems
3. **Add documents**: Upload your regulatory docs and methodology guides for RAG
4. **Configure scenarios**: Add custom shocks specific to your risk management
5. **Deploy**: Use Docker or Kubernetes for production

## Architecture Overview

```
User Interface (Streamlit)
        ↓
   Risk Engine (FinancePy)
   - Bond Pricing
   - Yield Curves
   - Risk Metrics
        ↓
   RAG Pipeline (LangChain)
   - Document Retrieval
   - LLM Generation
        ↓
   LLM Backend
   - Azure OpenAI (prod)
   - Local Model (dev)
```

## Support

- **Docs**: See README_COMPREHENSIVE.md for full documentation
- **Issues**: https://github.com/yourusername/fixed-income-risk-system/issues
- **GitHub**: https://github.com/yourusername/fixed-income-risk-system

---

**Happy analyzing!** 📊
