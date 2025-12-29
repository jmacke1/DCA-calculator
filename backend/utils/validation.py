"""Input validation utility functions."""

import re
from datetime import date, datetime
from typing import List

from backend import config


def validate_ticker(ticker: str) -> str:
    """
    Validate and normalize a stock ticker symbol.

    Args:
        ticker: Stock ticker symbol to validate

    Returns:
        Normalized ticker (uppercase, stripped)

    Raises:
        ValueError: If ticker is invalid
    """
    if not ticker:
        raise ValueError("Ticker symbol is required")

    ticker = ticker.strip().upper()

    # Allow only alphanumeric, dots, and hyphens
    if not re.match(r"^[A-Z0-9.-]+$", ticker):
        raise ValueError(
            "Ticker symbol can only contain letters, numbers, dots, and hyphens"
        )

    if len(ticker) > 10:
        raise ValueError("Ticker symbol is too long (max 10 characters)")

    return ticker


def validate_investment_amount(amount: float) -> float:
    """
    Validate investment amount.

    Args:
        amount: Investment amount to validate

    Returns:
        Validated amount

    Raises:
        ValueError: If amount is invalid
    """
    if amount is None:
        raise ValueError("Investment amount is required")

    if not isinstance(amount, (int, float)):
        raise ValueError("Investment amount must be a number")

    if amount < config.MIN_INVESTMENT_AMOUNT:
        raise ValueError(
            f"Investment amount must be at least ${config.MIN_INVESTMENT_AMOUNT}"
        )

    if amount > config.MAX_INVESTMENT_AMOUNT:
        raise ValueError(
            f"Investment amount cannot exceed ${config.MAX_INVESTMENT_AMOUNT:,.0f}"
        )

    return float(amount)


def validate_date_string(date_str: str) -> date:
    """
    Validate and parse a date string.

    Args:
        date_str: Date string in format YYYY-MM-DD

    Returns:
        Parsed date object

    Raises:
        ValueError: If date string is invalid
    """
    if not date_str:
        raise ValueError("Date is required")

    try:
        return datetime.strptime(date_str, "%Y-%m-%d").date()
    except ValueError:
        raise ValueError("Date must be in format YYYY-MM-DD")


def validate_ticker_list(tickers: List[str], max_count: int = 10) -> List[str]:
    """
    Validate and normalize a list of ticker symbols.

    Args:
        tickers: List of ticker symbols
        max_count: Maximum number of tickers allowed

    Returns:
        List of normalized tickers

    Raises:
        ValueError: If ticker list is invalid
    """
    if not tickers:
        raise ValueError("At least one ticker symbol is required")

    if not isinstance(tickers, list):
        raise ValueError("Tickers must be provided as a list")

    if len(tickers) > max_count:
        raise ValueError(f"Maximum {max_count} tickers allowed")

    # Validate each ticker and remove duplicates
    validated = []
    seen = set()

    for ticker in tickers:
        normalized = validate_ticker(ticker)
        if normalized not in seen:
            validated.append(normalized)
            seen.add(normalized)

    if not validated:
        raise ValueError("No valid tickers provided")

    return validated
