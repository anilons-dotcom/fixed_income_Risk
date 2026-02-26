"""Unit tests for data ingestion."""

import pytest
import pandas as pd
from pathlib import Path
import tempfile
from src.data_ingestion import PortfolioLoader, CurveDataLoader


class TestPortfolioLoader:
    """Tests for PortfolioLoader class."""
    
    @pytest.fixture
    def sample_csv(self):
        """Create a sample portfolio CSV."""
        data = {
            "ISIN": ["IT0005362552", "DE0001141409", "ES0000012947"],
            "issuer": ["Italian Ministry", "German Finance", "Spanish Treasury"],
            "coupon": ["2.0%", "1.5%", "2.5%"],
            "maturity_date": ["2032-02-26", "2033-07-21", "2034-10-31"],
            "notional": [1000000, 1500000, 800000],
            "currency": ["EUR", "EUR", "EUR"],
            "position_type": ["bond", "bond", "bond"],
            "rating": ["BBB+", "AAA", "A"],
            "country": ["Italy", "Germany", "Spain"],
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            df = pd.DataFrame(data)
            df.to_csv(f.name, index=False)
            return f.name
    
    def test_load_portfolio_csv(self, sample_csv):
        """Test loading a portfolio from CSV."""
        portfolio = PortfolioLoader.load_portfolio(sample_csv)
        
        assert len(portfolio) == 3, "Should have loaded 3 positions"
        assert "IT0005362552" in portfolio, "Should have Italian bond"
        
        # Check structure
        bond, notional = portfolio["IT0005362552"]
        assert notional == 1000000, "Notional should match"
        assert bond.issuer == "Italian Ministry", "Issuer should match"
    
    def test_coupon_parsing(self):
        """Test coupon rate parsing."""
        # Test percentage string
        coupon_bp = PortfolioLoader._parse_coupon("2.5%")
        assert coupon_bp == 250, "2.5% should parse to 250bp"
        
        # Test float
        coupon_bp = PortfolioLoader._parse_coupon(2.5)
        assert coupon_bp == 250, "2.5 should parse to 250bp"
        
        # Test string without %
        coupon_bp = PortfolioLoader._parse_coupon("3.0")
        assert coupon_bp == 300, "3.0 should parse to 300bp"


class TestCurveDataLoader:
    """Tests for CurveDataLoader class."""
    
    def test_tenor_parsing(self):
        """Test tenor label parsing."""
        # Test year notation
        years = CurveDataLoader._parse_tenor("5Y")
        assert years == 5.0, "5Y should parse to 5.0 years"
        
        # Test month notation
        years = CurveDataLoader._parse_tenor("3M")
        assert abs(years - 0.25) < 0.01, "3M should parse to ~0.25 years"
        
        years = CurveDataLoader._parse_tenor("6M")
        assert abs(years - 0.5) < 0.01, "6M should parse to ~0.5 years"
        
        # Test numeric
        years = CurveDataLoader._parse_tenor("10")
        assert years == 10.0, "10 should parse to 10.0 years"
    
    def test_from_market_instruments(self):
        """Test building curve from market instruments."""
        deposits = {"1M": 0.035, "3M": 0.034, "6M": 0.033}
        swaps = {"1Y": 0.033, "2Y": 0.032, "5Y": 0.030, "10Y": 0.028}
        
        curve = CurveDataLoader.from_market_instruments(deposits, {}, swaps)
        
        assert len(curve) == 7, "Should have 7 curve points"
        assert min(curve.keys()) < 0.1, "Should start with short tenors"
        assert max(curve.keys()) == 10.0, "Should end with 10Y"
        
        # Check rates are reasonable
        assert all(0.01 < rate < 0.05 for rate in curve.values()), "Rates should be reasonable"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
