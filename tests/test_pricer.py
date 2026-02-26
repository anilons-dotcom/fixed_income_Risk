"""Unit tests for the risk engine."""

import pytest
from datetime import date
from src.risk_engine.pricer import (
    BondInstrument,
    YieldCurve,
    BondPricer,
    Frequency,
    DayCountConvention,
)


@pytest.fixture
def eur_ois_curve():
    """Create a sample EUR OIS curve."""
    curve = YieldCurve(date(2024, 2, 26), name="EUR_OIS")
    
    # Add sample rates (zero rates as decimals)
    curve.add_rate(0.25, 0.035)   # 3M
    curve.add_rate(0.5, 0.034)    # 6M
    curve.add_rate(1.0, 0.033)    # 1Y
    curve.add_rate(2.0, 0.032)    # 2Y
    curve.add_rate(5.0, 0.030)    # 5Y
    curve.add_rate(10.0, 0.028)   # 10Y
    curve.add_rate(30.0, 0.027)   # 30Y
    
    return curve


@pytest.fixture
def sample_btp():
    """Create a sample Italian BTP bond."""
    return BondInstrument(
        isin="IT0005362552",
        issuer="Italian Ministry of Economy",
        issue_date=date(2022, 2, 26),
        maturity_date=date(2032, 2, 26),
        coupon_rate=200,  # 2.0%
        frequency=Frequency.SEMI_ANNUAL,
        day_count=DayCountConvention.ACT_365,
        market_price=99.5,
        face_value=100.0,
        rating="BBB+",
        country="Italy",
        currency="EUR",
    )


@pytest.fixture
def bond_pricer(eur_ois_curve):
    """Create a bond pricer with EUR OIS curve."""
    return BondPricer(eur_ois_curve)


class TestYieldCurve:
    """Tests for YieldCurve class."""
    
    def test_curve_initialization(self, eur_ois_curve):
        """Test curve is initialized correctly."""
        assert eur_ois_curve.name == "EUR_OIS"
        assert eur_ois_curve.curve_date == date(2024, 2, 26)
    
    def test_discount_factor(self, eur_ois_curve):
        """Test discount factor calculation."""
        df_1y = eur_ois_curve.discount_factor(date(2025, 2, 26))
        assert 0.9 < df_1y < 1.0, "1Y discount factor should be between 0.9 and 1.0"
        
        df_5y = eur_ois_curve.discount_factor(date(2029, 2, 26))
        assert df_5y < df_1y, "Longer maturity should have lower discount factor"
    
    def test_zero_rate(self, eur_ois_curve):
        """Test zero rate retrieval."""
        rate_1y = eur_ois_curve.zero_rate(date(2025, 2, 26))
        assert 0.025 < rate_1y < 0.040, "1Y zero rate should be around 3.3%"


class TestBondPricer:
    """Tests for BondPricer class."""
    
    def test_bond_pricing(self, bond_pricer, sample_btp):
        """Test basic bond pricing."""
        settlement_date = date(2024, 2, 26)
        metrics = bond_pricer.price_bond(sample_btp, settlement_date)
        
        # Check that all metrics are computed
        assert metrics.clean_price > 0
        assert metrics.dirty_price > 0
        assert 0 < metrics.yield_to_maturity < 0.10  # Reasonable YTM range
        assert metrics.modified_duration > 0
        assert metrics.convexity > 0
        assert metrics.dv01 > 0
        assert metrics.pv01 > 0
    
    def test_dirty_price_includes_accrual(self, bond_pricer, sample_btp):
        """Test that dirty price includes accrued interest."""
        settlement_date = date(2024, 2, 26)
        metrics = bond_pricer.price_bond(sample_btp, settlement_date)
        
        assert metrics.dirty_price >= metrics.clean_price, "Dirty price should be >= clean price"
    
    def test_dv01_calculation(self, bond_pricer, sample_btp):
        """Test DV01 calculation."""
        settlement_date = date(2024, 2, 26)
        metrics = bond_pricer.price_bond(sample_btp, settlement_date)
        
        # For a 10Y bond with ~3% yield and 100 notional
        # DV01 should be roughly: duration * notional * 0.0001
        # Expected DV01 ≈ 7.5 * 100 * 0.0001 = 0.075
        assert 0.05 < metrics.dv01 < 0.15, "DV01 should be reasonable for 10Y bond"
    
    def test_scenario_pnl(self, bond_pricer, sample_btp):
        """Test scenario P&L calculation."""
        settlement_date = date(2024, 2, 26)
        base_metrics = bond_pricer.price_bond(sample_btp, settlement_date)
        
        # Test parallel shift
        scenario = bond_pricer.scenario_pnl(
            sample_btp,
            settlement_date,
            base_metrics,
            shock_type="parallel",
            shock_size=50,  # +50bp
        )
        
        assert scenario.pnl_change < 0, "+50bp shock should hurt long bond"
        assert scenario.pnl_change_pct < 0, "P&L % should be negative"
        
        # Test -50bp shock
        scenario_down = bond_pricer.scenario_pnl(
            sample_btp,
            settlement_date,
            base_metrics,
            shock_type="parallel",
            shock_size=-50,  # -50bp
        )
        
        assert scenario_down.pnl_change > 0, "-50bp shock should help long bond"
        assert abs(scenario.pnl_change) > 0, "P&L should be non-zero"
    
    def test_key_rate_dv01(self, bond_pricer, sample_btp):
        """Test key-rate DV01 computation."""
        settlement_date = date(2024, 2, 26)
        
        kr_dv01 = bond_pricer.key_rate_dv01(sample_btp, settlement_date)
        
        # Should have estimates for all standard tenors
        assert "10Y" in kr_dv01, "Should have 10Y key-rate DV01"
        assert "5Y" in kr_dv01, "Should have 5Y key-rate DV01"
        
        # Sum of key-rate DV01s should be close to total DV01
        total_kr_dv01 = sum(kr_dv01.values())
        base_metrics = bond_pricer.price_bond(sample_btp, settlement_date)
        
        # Allow for some approximation error
        assert 0.8 * base_metrics.dv01 < total_kr_dv01 < 1.2 * base_metrics.dv01


class TestIntegration:
    """Integration tests."""
    
    def test_portfolio_pricing(self, bond_pricer):
        """Test pricing multiple bonds in a portfolio."""
        settlement_date = date(2024, 2, 26)
        
        bonds = [
            BondInstrument(
                isin=f"TEST{i:04d}",
                issuer=f"Issuer {i}",
                issue_date=date(2020, 1, 1),
                maturity_date=date(2024 + i, 12, 31),
                coupon_rate=200 + i * 50,
                frequency=Frequency.SEMI_ANNUAL,
                day_count=DayCountConvention.ACT_365,
                market_price=100.0,
                country="Test",
            )
            for i in range(1, 6)
        ]
        
        total_dv01 = 0.0
        for bond in bonds:
            metrics = bond_pricer.price_bond(bond, settlement_date)
            assert metrics.dv01 > 0
            total_dv01 += metrics.dv01
        
        assert total_dv01 > 0, "Portfolio should have non-zero DV01"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
