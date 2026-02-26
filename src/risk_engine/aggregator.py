"""Portfolio risk aggregation and bucketing by various dimensions."""

from dataclasses import dataclass, field
from typing import Dict, List, Optional
from datetime import date
import pandas as pd
import numpy as np

from .pricer import BondInstrument, BondPricer, YieldCurve, RiskMetrics


@dataclass
class RiskBucketSummary:
    """Risk metrics summarized for a bucket (issuer, rating, country, etc.)."""
    
    bucket_key: str
    notional: float = 0.0
    weighted_price: float = 0.0
    weighted_duration: float = 0.0
    total_dv01: float = 0.0
    total_pv01: float = 0.0
    key_rate_dv01: Dict[str, float] = field(default_factory=dict)
    position_count: int = 0
    average_rating: Optional[str] = None
    countries: List[str] = field(default_factory=list)


@dataclass
class PortfolioRiskSummary:
    """Summary of portfolio risk metrics."""
    
    as_of_date: date
    total_notional: float = 0.0
    weighted_duration: float = 0.0
    total_dv01: float = 0.0
    total_pv01: float = 0.0
    
    # Risk bucketing
    by_issuer: Dict[str, RiskBucketSummary] = field(default_factory=dict)
    by_rating: Dict[str, RiskBucketSummary] = field(default_factory=dict)
    by_country: Dict[str, RiskBucketSummary] = field(default_factory=dict)
    by_sector: Dict[str, RiskBucketSummary] = field(default_factory=dict)
    by_tenor_bucket: Dict[str, RiskBucketSummary] = field(default_factory=dict)
    
    # Scenario analysis
    scenarios: Dict[str, float] = field(default_factory=dict)


class PortfolioRiskAggregator:
    """Aggregates risk metrics across a portfolio of bonds."""
    
    def __init__(self, yield_curve: YieldCurve):
        """
        Initialize the aggregator.
        
        Args:
            yield_curve: YieldCurve to use for pricing
        """
        self.yield_curve = yield_curve
        self.pricer = BondPricer(yield_curve)
        self.positions: Dict[str, BondInstrument] = {}
        self.position_quantities: Dict[str, float] = {}  # Notional amounts
    
    def add_position(
        self, isin: str, bond: BondInstrument, notional: float
    ) -> None:
        """
        Add a bond position to the portfolio.
        
        Args:
            isin: ISIN identifier
            bond: BondInstrument object
            notional: Notional amount (e.g., 1000000 for €1M)
        """
        self.positions[isin] = bond
        self.position_quantities[isin] = notional
    
    def aggregate_risk(
        self, settlement_date: date, tenor_buckets: Optional[List[str]] = None
    ) -> PortfolioRiskSummary:
        """
        Aggregate risk metrics for the entire portfolio.
        
        Args:
            settlement_date: Date for pricing
            tenor_buckets: List of tenor bucket labels (e.g., ['1Y', '2Y', '5Y', '10Y', '30Y'])
            
        Returns:
            PortfolioRiskSummary with aggregated metrics
        """
        if tenor_buckets is None:
            tenor_buckets = ["0-2Y", "2-5Y", "5-10Y", "10-30Y", "30Y+"]
        
        summary = PortfolioRiskSummary(as_of_date=settlement_date)
        
        # Price all positions and aggregate
        for isin, bond in self.positions.items():
            notional = self.position_quantities[isin]
            
            metrics = self.pricer.price_bond(bond, settlement_date)
            
            # Update portfolio totals
            summary.total_notional += notional
            weighted_dv01 = metrics.dv01 * (notional / bond.face_value)
            summary.total_dv01 += weighted_dv01
            summary.total_pv01 += weighted_dv01
            
            # Aggregate by issuer
            self._aggregate_to_bucket(
                summary.by_issuer, bond.issuer, bond, notional, metrics
            )
            
            # Aggregate by rating
            if bond.rating:
                self._aggregate_to_bucket(
                    summary.by_rating, bond.rating, bond, notional, metrics
                )
            
            # Aggregate by country
            if bond.country:
                self._aggregate_to_bucket(
                    summary.by_country, bond.country, bond, notional, metrics
                )
            
            # Aggregate by sector
            if bond.sector:
                self._aggregate_to_bucket(
                    summary.by_sector, bond.sector, bond, notional, metrics
                )
            
            # Aggregate by tenor bucket
            tenor_key = self._get_tenor_bucket(bond.maturity_date, settlement_date, tenor_buckets)
            self._aggregate_to_bucket(
                summary.by_tenor_bucket, tenor_key, bond, notional, metrics
            )
        
        return summary
    
    @staticmethod
    def _aggregate_to_bucket(
        bucket_dict: Dict[str, RiskBucketSummary],
        bucket_key: str,
        bond: BondInstrument,
        notional: float,
        metrics: RiskMetrics,
    ) -> None:
        """Helper to aggregate metrics into a bucket."""
        if bucket_key not in bucket_dict:
            bucket_dict[bucket_key] = RiskBucketSummary(bucket_key=bucket_key)
        
        bucket = bucket_dict[bucket_key]
        bucket.notional += notional
        bucket.total_dv01 += metrics.dv01 * (notional / bond.face_value)
        bucket.total_pv01 += metrics.pv01 * (notional / bond.face_value)
        bucket.weighted_duration += metrics.modified_duration * (notional / bond.face_value)
        bucket.position_count += 1
        
        if bucket.countries and bond.country and bond.country not in bucket.countries:
            bucket.countries.append(bond.country)
        elif bond.country:
            bucket.countries = [bond.country]
    
    @staticmethod
    def _get_tenor_bucket(maturity_date: date, settlement_date: date, buckets: List[str]) -> str:
        """Assign a bond to a tenor bucket based on time to maturity."""
        days_to_maturity = (maturity_date - settlement_date).days
        years_to_maturity = days_to_maturity / 365.25
        
        if years_to_maturity <= 2:
            return "0-2Y"
        elif years_to_maturity <= 5:
            return "2-5Y"
        elif years_to_maturity <= 10:
            return "5-10Y"
        elif years_to_maturity <= 30:
            return "10-30Y"
        else:
            return "30Y+"
    
    def scenario_analysis(
        self, settlement_date: date, scenarios: Dict[str, Dict[str, float]]
    ) -> Dict[str, float]:
        """
        Run scenario analysis for the portfolio.
        
        Args:
            settlement_date: Date for pricing
            scenarios: Dict with scenario names -> shock definitions
                      e.g., {'parallel_50bp': {'type': 'parallel', 'size': 50}}
            
        Returns:
            Dictionary mapping scenario names to total P&L
        """
        results = {}
        
        # Get base case metrics for all positions
        base_metrics = {}
        for isin, bond in self.positions.items():
            base_metrics[isin] = self.pricer.price_bond(bond, settlement_date)
        
        for scenario_name, shock_def in scenarios.items():
            total_pnl = 0.0
            
            for isin, bond in self.positions.items():
                notional = self.position_quantities[isin]
                scenario_result = self.pricer.scenario_pnl(
                    bond,
                    settlement_date,
                    base_metrics[isin],
                    shock_def.get("type", "parallel"),
                    shock_def.get("size", 0),
                )
                total_pnl += scenario_result.pnl_change * (notional / bond.face_value)
            
            results[scenario_name] = total_pnl
        
        return results
