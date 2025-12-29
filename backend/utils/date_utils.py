"""Utility functions for date manipulation and validation."""

from datetime import date, datetime, timedelta
from typing import List
import pandas as pd


def generate_dca_dates(start_date: date, end_date: date) -> List[date]:
    """
    Generate bimonthly investment dates (1st and 15th) between start and end dates.

    Args:
        start_date: Start date for DCA period
        end_date: End date for DCA period

    Returns:
        List of dates representing the 1st and 15th of each month
    """
    dates = []
    current = start_date

    # Start from the first investment date (either 1st or 15th)
    if current.day <= 1:
        current = date(current.year, current.month, 1)
    elif current.day <= 15:
        current = date(current.year, current.month, 15)
    else:
        # Move to next month's 1st
        if current.month == 12:
            current = date(current.year + 1, 1, 1)
        else:
            current = date(current.year, current.month + 1, 1)

    # Generate dates
    while current <= end_date:
        dates.append(current)

        # Alternate between 1st and 15th
        if current.day == 1:
            current = date(current.year, current.month, 15)
        else:  # current.day == 15
            # Move to next month's 1st
            if current.month == 12:
                current = date(current.year + 1, 1, 1)
            else:
                current = date(current.year, current.month + 1, 1)

    return dates


def find_nearest_trading_day(target_date: date, stock_data: pd.DataFrame) -> pd.Timestamp:
    """
    Find the nearest previous trading day for a given date.

    If the target date is not a trading day (weekend/holiday), finds the most
    recent previous trading day in the stock data.

    Args:
        target_date: The target date to find a trading day for
        stock_data: DataFrame with DatetimeIndex containing stock price data

    Returns:
        The nearest previous trading day as a pandas Timestamp

    Raises:
        ValueError: If no trading day exists before the target date
    """
    # Get the timezone from the stock data index if it has one
    tz = stock_data.index.tz if hasattr(stock_data.index, 'tz') else None

    # Create timestamp with matching timezone
    target_ts = pd.Timestamp(target_date, tz=tz)

    # Normalize to date-only for comparison
    target_date_only = target_ts.normalize()

    # Find matching date
    matching_dates = stock_data.index[stock_data.index.normalize() == target_date_only]
    if len(matching_dates) > 0:
        return matching_dates[0]

    # Find the nearest previous trading day
    previous_dates = stock_data.index[stock_data.index.normalize() < target_date_only]

    if len(previous_dates) == 0:
        raise ValueError(f"No trading data available before {target_date}")

    return previous_dates[-1]


def validate_date_range(start_date: date, end_date: date) -> None:
    """
    Validate that the date range is valid for DCA calculations.

    Args:
        start_date: Start date
        end_date: End date

    Raises:
        ValueError: If the date range is invalid
    """
    today = date.today()

    if start_date >= end_date:
        raise ValueError("Start date must be before end date")

    if end_date > today:
        raise ValueError("End date cannot be in the future")

    if start_date > today:
        raise ValueError("Start date cannot be in the future")

    # Check minimum period (at least 2 months for meaningful DCA)
    min_end_date = start_date + timedelta(days=60)
    if end_date < min_end_date:
        raise ValueError("Date range must be at least 2 months for DCA calculations")


def calculate_years_between(start_date: date, end_date: date) -> float:
    """
    Calculate the number of years between two dates as a float.

    Args:
        start_date: Start date
        end_date: End date

    Returns:
        Number of years as a float (e.g., 2.5 for 2 years and 6 months)
    """
    days = (end_date - start_date).days
    return days / 365.25  # Account for leap years


def parse_date(date_str: str) -> date:
    """
    Parse a date string in various formats to a date object.

    Supported formats:
    - YYYY-MM-DD
    - MM/DD/YYYY
    - DD-MM-YYYY

    Args:
        date_str: Date string to parse

    Returns:
        Parsed date object

    Raises:
        ValueError: If the date string cannot be parsed
    """
    formats = [
        "%Y-%m-%d",
        "%m/%d/%Y",
        "%d-%m-%Y",
        "%Y/%m/%d",
    ]

    for fmt in formats:
        try:
            return datetime.strptime(date_str, fmt).date()
        except ValueError:
            continue

    raise ValueError(f"Unable to parse date: {date_str}. Expected format: YYYY-MM-DD")
