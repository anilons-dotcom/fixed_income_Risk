"""Data ingestion module for loading positions and market data."""

from pathlib import Path
from typing import Dict, List, Optional, Tuple
from datetime import date
import pandas as pd
import numpy as np

from risk_engine.pricer import BondInstrument, Frequency, DayCountConvention


class PortfolioLoader:
    """Loads bond portfolios from CSV or Excel files."""
    
    # Expected columns in portfolio file
    REQUIRED_COLUMNS = {
        "ISIN", "issuer", "coupon", "maturity_date", "notional",
        "currency", "position_type"
    }
    
    OPTIONAL_COLUMNS = {
        "rating", "country", "sector", "market_price", "credit_spread"
    }
    
    @staticmethod
    def load_portfolio(file_path: str) -> Dict[str, Tuple[BondInstrument, float]]:
        """
        Load a portfolio from CSV or Excel file.
        
        Args:
            file_path: Path to portfolio file (.csv or .xlsx)
            
        Returns:
            Dictionary mapping ISIN -> (BondInstrument, notional_amount)
        """
        path = Path(file_path)
        
        if path.suffix.lower() == ".csv":
            df = pd.read_csv(file_path)
        elif path.suffix.lower() in [".xlsx", ".xls"]:
            df = pd.read_excel(file_path)
        else:
            raise ValueError(f"Unsupported file format: {path.suffix}")
        
        # Validate columns
        missing_cols = PortfolioLoader.REQUIRED_COLUMNS - set(df.columns)
        if missing_cols:
            raise ValueError(f"Missing required columns: {missing_cols}")
        
        portfolio = {}
        
        for idx, row in df.iterrows():
            try:
                isin = str(row["ISIN"]).strip()
                
                # Parse maturity date
                if isinstance(row["maturity_date"], str):
                    maturity = pd.to_datetime(row["maturity_date"]).date()
                else:
                    maturity = row["maturity_date"].date() if hasattr(row["maturity_date"], "date") else row["maturity_date"]
                
                # Estimate issue date (assume issued 10 years before maturity for simplicity)
                # In production, this should come from data feed
                years_to_maturity = (maturity - date.today()).days / 365.25
                estimated_issue_date = date.today() - pd.Timedelta(days=max(0, 10*365 - years_to_maturity*365)).days
                
                bond = BondInstrument(
                    isin=isin,
                    issuer=str(row["issuer"]).strip(),
                    issue_date=estimated_issue_date,
                    maturity_date=maturity,
                    coupon_rate=PortfolioLoader._parse_coupon(row["coupon"]),
                    frequency=Frequency.SEMI_ANNUAL,  # Default: assume EU convention
                    day_count=DayCountConvention.ACT_365,  # Default: assume ACT/365
                    market_price=float(row.get("market_price", 100.0)),
                    currency=str(row.get("currency", "EUR")).upper(),
                    rating=str(row.get("rating", "")).strip() or None,
                    country=str(row.get("country", "")).strip() or None,
                    sector=str(row.get("sector", "")).strip() or None,
                    credit_spread=float(row.get("credit_spread", 0.0)),
                )
                
                notional = float(row["notional"])
                portfolio[isin] = (bond, notional)
                
            except Exception as e:
                print(f"Error loading row {idx}: {e}")
                continue
        
        return portfolio
    
    @staticmethod
    def _parse_coupon(coupon_value) -> float:
        """
        Parse coupon rate and convert to basis points.
        
        Args:
            coupon_value: Coupon as string or float (e.g., "2.5%" or 2.5)
            
        Returns:
            Coupon rate in basis points (e.g., 250)
        """
        if isinstance(coupon_value, str):
            coupon_str = coupon_value.strip().rstrip("%")
            coupon_float = float(coupon_str)
        else:
            coupon_float = float(coupon_value)
        
        # Convert percentage to basis points
        return coupon_float * 100.0


class CurveDataLoader:
    """Loads yield curve data from various sources."""
    
    @staticmethod
    def load_from_csv(
        file_path: str, tenor_col: str = "tenor", rate_col: str = "rate"
    ) -> Dict[float, float]:
        """
        Load curve data from CSV file.
        
        Args:
            file_path: Path to CSV file with tenor and rate columns
            tenor_col: Column name for tenor (in years)
            rate_col: Column name for zero rate (as decimal)
            
        Returns:
            Dictionary mapping tenor (years) -> rate (decimal)
        """
        df = pd.read_csv(file_path)
        
        if tenor_col not in df.columns or rate_col not in df.columns:
            raise ValueError(f"Columns {tenor_col} or {rate_col} not found in file")
        
        curve_data = {}
        for _, row in df.iterrows():
            tenor = float(row[tenor_col])
            rate = float(row[rate_col])
            curve_data[tenor] = rate
        
        return curve_data
    
    @staticmethod
    def from_market_instruments(
        deposits: Dict[str, float],
        futures: Dict[str, float],
        swaps: Dict[str, float],
    ) -> Dict[float, float]:
        """
        Build a curve from market instruments (deposits, futures, swaps).
        
        This is a simplified version. In production, use bootstrap algorithm
        from FinancePy or other library.
        
        Args:
            deposits: Dict mapping tenor_label (e.g., '1M', '3M') -> rate
            futures: Dict mapping tenor_label -> rate
            swaps: Dict mapping tenor_label (e.g., '1Y', '2Y', ...) -> rate
            
        Returns:
            Dictionary mapping tenor (years) -> zero rate (decimal)
        """
        curve_data = {}
        
        # Add deposits (short end)
        for tenor_label, rate in deposits.items():
            years = CurveDataLoader._parse_tenor(tenor_label)
            if years is not None:
                curve_data[years] = rate
        
        # Add swaps (medium/long end)
        for tenor_label, rate in swaps.items():
            years = CurveDataLoader._parse_tenor(tenor_label)
            if years is not None:
                curve_data[years] = rate
        
        # Sort by tenor
        return dict(sorted(curve_data.items()))
    
    @staticmethod
    def _parse_tenor(tenor_label: str) -> Optional[float]:
        """
        Parse tenor label to years.
        
        Examples:
            '1M' -> 0.0833
            '3M' -> 0.25
            '1Y' -> 1.0
            '10Y' -> 10.0
        """
        tenor_label = str(tenor_label).upper().strip()
        
        if tenor_label.endswith("M"):
            months = int(tenor_label[:-1])
            return months / 12.0
        elif tenor_label.endswith("Y"):
            return float(tenor_label[:-1])
        else:
            try:
                return float(tenor_label)
            except:
                return None
