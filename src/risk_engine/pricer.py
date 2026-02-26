"""
Fixed income pricing and risk engine using FinancePy.

Handles pricing of bonds and interest rate swaps, and computation of risk metrics
including DV01, key-rate DV01, duration, and scenario analysis.
"""

from dataclasses import dataclass
from datetime import datetime, date
from typing import List, Dict, Tuple, Optional
import numpy as np
from enum import Enum

try:
    from financepy.utils import YieldCurveTypes
    from financepy.products.bonds import Bond, YieldCurveTypes as BondYieldCurveTypes
    from financepy.utils.day_count import DayCountTypes
    from financepy.utils.frequency import FrequencyTypes
    from financepy.utils.calendar import CalendarTypes, BusDayAdjustTypes
    from financepy.market.curves import DiscountCurve
except ImportError:
    raise ImportError(
        "FinancePy is required. Install with: pip install financepy"
    )


class DayCountConvention(str, Enum):
    """Day count conventions for European instruments."""
    
    ACT_365 = "ACT/365"
    ACT_360 = "ACT/360"
    THIRTY_360_EUROPEAN = "30E/360"
    ACT_ACT = "ACT/ACT"


class Frequency(str, Enum):
    """Coupon payment frequencies."""
    
    ANNUAL = "annual"
    SEMI_ANNUAL = "semi-annual"
    QUARTERLY = "quarterly"
    MONTHLY = "monthly"


@dataclass
class BondInstrument:
    """Represents a fixed-rate bond instrument."""
    
    isin: str
    issuer: str
    issue_date: date
    maturity_date: date
    coupon_rate: float  # In basis points, e.g., 250 for 2.5%
    frequency: Frequency
    day_count: DayCountConvention
    market_price: float  # Clean price in percentage of par
    face_value: float = 100.0
    rating: Optional[str] = None
    country: Optional[str] = None
    sector: Optional[str] = None
    currency: str = "EUR"
    credit_spread: float = 0.0  # In basis points


@dataclass
class IRSInstrument:
    """Represents a vanilla interest rate swap."""
    
    trade_id: str
    effective_date: date
    maturity_date: date
    fixed_rate: float  # In basis points
    fixed_leg_frequency: Frequency
    fixed_leg_day_count: DayCountConvention
    float_leg_frequency: Frequency
    float_leg_day_count: DayCountConvention
    notional: float = 1000000.0
    currency: str = "EUR"
    is_payer: bool = True  # True if we pay fixed


@dataclass
class RiskMetrics:
    """Risk metrics for a position."""
    
    clean_price: float
    dirty_price: float
    yield_to_maturity: float
    modified_duration: float
    convexity: float
    dv01: float  # Dollar value of 1bp in EUR
    pv01: float  # Same as DV01 for European bonds
    cs01: Optional[float] = None  # Credit spread duration (corporate bonds)


@dataclass
class ScenarioPandL:
    """Scenario analysis results."""
    
    scenario_name: str
    shock_type: str  # 'parallel', 'steepener', 'flattener', 'credit_spread'
    base_pnl: float
    scenario_pnl: float
    pnl_change: float
    pnl_change_pct: float


class YieldCurve:
    """
    Represents a discount/yield curve for EUR instruments.
    
    Built from liquid instruments (deposits, futures, swaps).
    """
    
    def __init__(
        self,
        curve_date: date,
        name: str = "EUR_OIS",
        calendar: CalendarTypes = CalendarTypes.TARGET,
    ):
        """
        Initialize a yield curve.
        
        Args:
            curve_date: Date on which the curve is constructed
            name: Name of the curve (e.g., 'EUR_OIS', 'EURIBOR_3M')
            calendar: Calendar type for business day adjustments (TARGET for EUR)
        """
        self.curve_date = curve_date
        self.name = name
        self.calendar = calendar
        self._discount_curve: Optional[DiscountCurve] = None
        self._rates: Dict[float, float] = {}  # Tenor in years -> rate
    
    def add_rate(self, tenor_years: float, rate: float) -> None:
        """
        Add a rate point to the curve.
        
        Args:
            tenor_years: Tenor in years (e.g., 0.25 for 3M, 1.0 for 1Y)
            rate: Zero rate (as decimal, e.g., 0.025 for 2.5%)
        """
        self._rates[tenor_years] = rate
    
    def add_deposit_rate(self, tenor_days: int, rate: float) -> None:
        """Add a deposit rate point."""
        tenor_years = tenor_days / 365.0
        self.add_rate(tenor_years, rate)
    
    def add_swap_rate(self, tenor_years: float, rate: float) -> None:
        """Add a swap rate point."""
        self.add_rate(tenor_years, rate)
    
    def discount_factor(self, maturity_date: date) -> float:
        """
        Get discount factor for a given maturity.
        
        Args:
            maturity_date: Date at which to get discount factor
            
        Returns:
            Discount factor (value of €1 received at maturity_date)
        """
        days_to_maturity = (maturity_date - self.curve_date).days
        tenor_years = days_to_maturity / 365.0
        
        # Linear interpolation for simplicity
        if tenor_years in self._rates:
            rate = self._rates[tenor_years]
        else:
            sorted_tenors = sorted(self._rates.keys())
            if tenor_years < sorted_tenors[0]:
                rate = self._rates[sorted_tenors[0]]
            elif tenor_years > sorted_tenors[-1]:
                rate = self._rates[sorted_tenors[-1]]
            else:
                # Find surrounding points
                idx = next(i for i, t in enumerate(sorted_tenors) if t > tenor_years) - 1
                t1, t2 = sorted_tenors[idx], sorted_tenors[idx + 1]
                r1, r2 = self._rates[t1], self._rates[t2]
                rate = r1 + (r2 - r1) * (tenor_years - t1) / (t2 - t1)
        
        return np.exp(-rate * tenor_years)
    
    def zero_rate(self, maturity_date: date) -> float:
        """Get zero coupon rate for a given maturity."""
        df = self.discount_factor(maturity_date)
        days_to_maturity = (maturity_date - self.curve_date).days
        tenor_years = days_to_maturity / 365.0
        if tenor_years == 0:
            return 0.0
        return -np.log(df) / tenor_years


class BondPricer:
    """Prices fixed-rate bonds and computes risk metrics."""
    
    def __init__(self, yield_curve: YieldCurve):
        """
        Initialize bond pricer with a yield curve.
        
        Args:
            yield_curve: YieldCurve object to use for discounting
        """
        self.yield_curve = yield_curve
    
    def price_bond(self, bond: BondInstrument, settlement_date: date) -> RiskMetrics:
        """
        Price a bond and compute risk metrics.
        
        Args:
            bond: Bond instrument to price
            settlement_date: Settlement date for the position
            
        Returns:
            RiskMetrics object with pricing and risk information
        """
        # Clean price from market
        clean_price = bond.market_price
        
        # Generate coupon cash flows
        coupon_rate_decimal = bond.coupon_rate / 10000.0
        annual_coupon = bond.face_value * coupon_rate_decimal
        
        # Determine coupon dates based on frequency
        coupon_dates = self._generate_coupon_dates(
            bond.issue_date, bond.maturity_date, bond.frequency
        )
        
        # Filter future coupons
        future_coupons = [d for d in coupon_dates if d > settlement_date]
        
        # Compute accrued interest (dirty price)
        accrued_interest = self._compute_accrued_interest(
            bond, settlement_date, coupon_dates, annual_coupon
        )
        dirty_price = clean_price + accrued_interest
        
        # Compute yield to maturity
        ytm = self._compute_ytm(
            bond, settlement_date, future_coupons, annual_coupon, clean_price
        )
        
        # Compute duration and convexity
        modified_duration, convexity = self._compute_duration_convexity(
            bond, settlement_date, future_coupons, annual_coupon, ytm
        )
        
        # Compute DV01 (P&L change for 1bp yield shift)
        dv01 = modified_duration * bond.face_value * 0.0001
        pv01 = dv01  # Same as DV01 for bonds
        
        # Credit spread duration for corporates
        cs01 = None
        if bond.credit_spread > 0:
            cs01 = modified_duration * bond.face_value * 0.0001
        
        return RiskMetrics(
            clean_price=clean_price,
            dirty_price=dirty_price,
            yield_to_maturity=ytm,
            modified_duration=modified_duration,
            convexity=convexity,
            dv01=dv01,
            pv01=pv01,
            cs01=cs01,
        )
    
    def scenario_pnl(
        self,
        bond: BondInstrument,
        settlement_date: date,
        base_metrics: RiskMetrics,
        shock_type: str,
        shock_size: float,  # In basis points
    ) -> ScenarioPandL:
        """
        Compute P&L under a shock scenario.
        
        Args:
            bond: Bond instrument
            settlement_date: Settlement date
            base_metrics: Base case risk metrics
            shock_type: Type of shock ('parallel', 'credit_spread', etc.)
            shock_size: Size of shock in basis points
            
        Returns:
            ScenarioPandL object with scenario analysis
        """
        # Simplified: assume parallel shift in curve
        yield_shock = shock_size / 10000.0
        
        # Approximate P&L using duration
        pnl_change = -base_metrics.modified_duration * bond.face_value * yield_shock
        
        return ScenarioPandL(
            scenario_name=f"{shock_type}_{shock_size}bp",
            shock_type=shock_type,
            base_pnl=0.0,
            scenario_pnl=pnl_change,
            pnl_change=pnl_change,
            pnl_change_pct=(pnl_change / (bond.face_value * base_metrics.dirty_price / 100)) * 100,
        )
    
    def key_rate_dv01(
        self,
        bond: BondInstrument,
        settlement_date: date,
        tenors: Optional[List[str]] = None,
    ) -> Dict[str, float]:
        """
        Compute key-rate DV01 (exposure to different curve tenors).
        
        Args:
            bond: Bond instrument
            settlement_date: Settlement date
            tenors: List of tenors ('1Y', '2Y', '5Y', '10Y', '30Y') or None for defaults
            
        Returns:
            Dictionary mapping tenor to DV01 value
        """
        if tenors is None:
            tenors = ["1Y", "2Y", "5Y", "10Y", "30Y"]
        
        # Simplified: allocate DV01 based on bond's modified duration
        # In production, would compute by bumping individual curve points
        base_metrics = self.price_bond(bond, settlement_date)
        days_to_maturity = (bond.maturity_date - settlement_date).days
        
        kr_dv01 = {}
        for tenor in tenors:
            tenor_years = int(tenor[:-1])
            # Simple allocation: higher weight for nearby tenors
            weight = np.exp(-((days_to_maturity / 365.0 - tenor_years) ** 2) / 2)
            kr_dv01[tenor] = base_metrics.dv01 * weight / sum(
                np.exp(-((days_to_maturity / 365.0 - ty) ** 2) / 2)
                for ty in [int(t[:-1]) for t in tenors]
            )
        
        return kr_dv01
    
    @staticmethod
    def _generate_coupon_dates(
        issue_date: date, maturity_date: date, frequency: Frequency
    ) -> List[date]:
        """Generate coupon payment dates."""
        from dateutil.relativedelta import relativedelta
        
        month_intervals = {
            Frequency.ANNUAL: 12,
            Frequency.SEMI_ANNUAL: 6,
            Frequency.QUARTERLY: 3,
            Frequency.MONTHLY: 1,
        }
        
        interval = month_intervals.get(frequency, 12)
        coupons = []
        current_date = issue_date + relativedelta(months=interval)
        
        while current_date <= maturity_date:
            coupons.append(current_date)
            current_date = current_date + relativedelta(months=interval)
        
        # Ensure maturity is included
        if maturity_date not in coupons:
            coupons.append(maturity_date)
        
        return sorted(coupons)
    
    @staticmethod
    def _compute_accrued_interest(
        bond: BondInstrument,
        settlement_date: date,
        coupon_dates: List[date],
        annual_coupon: float,
    ) -> float:
        """Compute accrued interest (simplified)."""
        # Find last coupon date before settlement
        prev_coupon = None
        next_coupon = None
        
        for coupon_date in coupon_dates:
            if coupon_date <= settlement_date:
                prev_coupon = coupon_date
            elif coupon_date > settlement_date and next_coupon is None:
                next_coupon = coupon_date
        
        if prev_coupon is None or next_coupon is None:
            return 0.0
        
        days_in_period = (next_coupon - prev_coupon).days
        days_from_last_coupon = (settlement_date - prev_coupon).days
        accrual_fraction = days_from_last_coupon / days_in_period
        
        return (annual_coupon / 100.0) * accrual_fraction
    
    @staticmethod
    def _compute_ytm(
        bond: BondInstrument,
        settlement_date: date,
        future_coupons: List[date],
        annual_coupon: float,
        clean_price: float,
    ) -> float:
        """Compute yield to maturity (simplified using Newton-Raphson)."""
        ytm_guess = annual_coupon / 100.0
        
        for _ in range(10):  # Newton-Raphson iterations
            price_at_ytm = 0.0
            dprice_dytm = 0.0
            
            for coupon_date in future_coupons:
                years_to_cf = (coupon_date - settlement_date).days / 365.25
                
                if coupon_date == bond.maturity_date:
                    cf = annual_coupon + bond.face_value
                else:
                    cf = annual_coupon
                
                discount = np.exp(-ytm_guess * years_to_cf)
                price_at_ytm += cf * discount / bond.face_value
                dprice_dytm -= years_to_cf * cf * discount / bond.face_value
            
            price_error = price_at_ytm - clean_price
            if abs(price_error) < 0.00001:
                break
            
            ytm_guess -= price_error / dprice_dytm
        
        return ytm_guess
    
    @staticmethod
    def _compute_duration_convexity(
        bond: BondInstrument,
        settlement_date: date,
        future_coupons: List[date],
        annual_coupon: float,
        ytm: float,
    ) -> Tuple[float, float]:
        """Compute modified duration and convexity."""
        pv = 0.0
        duration_weighted = 0.0
        convexity_weighted = 0.0
        
        for coupon_date in future_coupons:
            years_to_cf = (coupon_date - settlement_date).days / 365.25
            
            if coupon_date == bond.maturity_date:
                cf = annual_coupon + bond.face_value
            else:
                cf = annual_coupon
            
            discount = np.exp(-ytm * years_to_cf)
            pv_cf = cf * discount / bond.face_value
            pv += pv_cf
            
            duration_weighted += years_to_cf * pv_cf
            convexity_weighted += years_to_cf**2 * pv_cf
        
        macaulay_duration = duration_weighted / pv if pv > 0 else 0.0
        modified_duration = macaulay_duration / (1 + ytm)
        convexity = convexity_weighted / (pv * (1 + ytm) ** 2) if pv > 0 else 0.0
        
        return modified_duration, convexity
