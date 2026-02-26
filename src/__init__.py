"""Main module initialization."""

__version__ = "0.1.0"
__author__ = "Fixed Income Risk Team"
__license__ = "MIT"

import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Import main modules for convenience
from src.risk_engine import (
    BondInstrument,
    YieldCurve,
    BondPricer,
    PortfolioRiskAggregator,
)
from src.data_ingestion import PortfolioLoader, CurveDataLoader
from src.rag_pipeline import RAGPipeline, DocumentIngester
from src.ms_integration import AzureADAuth, GraphAPIClient

__all__ = [
    "BondInstrument",
    "YieldCurve",
    "BondPricer",
    "PortfolioRiskAggregator",
    "PortfolioLoader",
    "CurveDataLoader",
    "RAGPipeline",
    "DocumentIngester",
    "AzureADAuth",
    "GraphAPIClient",
]
