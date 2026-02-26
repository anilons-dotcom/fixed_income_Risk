"""Utility functions for the fixed income risk system."""

from datetime import date, datetime
from typing import List, Dict
import logging

logger = logging.getLogger(__name__)


def date_to_string(d: date) -> str:
    """Convert date to ISO format string."""
    return d.isoformat()


def string_to_date(s: str) -> date:
    """Convert ISO format string to date."""
    return datetime.fromisoformat(s).date()


def business_days_between(start_date: date, end_date: date, holidays: List[date] = None) -> int:
    """
    Calculate business days between two dates (excluding weekends and holidays).
    
    Args:
        start_date: Start date
        end_date: End date
        holidays: List of holiday dates to exclude
        
    Returns:
        Number of business days
    """
    from datetime import timedelta
    
    if holidays is None:
        holidays = []
    
    holidays_set = set(holidays)
    business_days = 0
    current = start_date
    
    while current <= end_date:
        # Check if weekday (Monday=0, Sunday=6) and not a holiday
        if current.weekday() < 5 and current not in holidays_set:
            business_days += 1
        current += timedelta(days=1)
    
    return business_days


def years_between(start_date: date, end_date: date) -> float:
    """
    Calculate years between two dates (using 365-day year).
    
    Args:
        start_date: Start date
        end_date: End date
        
    Returns:
        Number of years (decimal)
    """
    days = (end_date - start_date).days
    return days / 365.0


def basis_points_to_decimal(bp: float) -> float:
    """Convert basis points to decimal (e.g., 100bp -> 0.01)."""
    return bp / 10000.0


def decimal_to_basis_points(dec: float) -> float:
    """Convert decimal to basis points (e.g., 0.01 -> 100bp)."""
    return dec * 10000.0


def format_currency(amount: float, currency: str = "EUR", decimals: int = 2) -> str:
    """Format amount as currency string."""
    symbol = {
        "EUR": "€",
        "USD": "$",
        "GBP": "£",
        "JPY": "¥",
    }.get(currency, currency)
    
    return f"{symbol}{amount:,.{decimals}f}"


def format_percentage(value: float, decimals: int = 2) -> str:
    """Format as percentage string."""
    return f"{value * 100:.{decimals}f}%"
