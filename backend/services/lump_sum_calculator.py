"""Service for calculating lump sum investment returns."""

from datetime import date
from typing import Dict, Any
import pandas as pd

from backend.services.stock_data import StockDataService
from backend.utils.date_utils import (
    find_nearest_trading_day,
    calculate_years_between,
)


class LumpSumCalculatorService:
    """Service for calculating lump sum investment returns."""

    def __init__(self, stock_data_service: StockDataService = None):
        """
        Initialize the lump sum calculator service.

        Args:
            stock_data_service: Service for fetching stock data
        """
        self.stock_data_service = stock_data_service or StockDataService()

    def calculate_lump_sum(
        self, ticker: str, start_date: date, end_date: date, total_amount: float
    ) -> Dict[str, Any]:
        """
        Calculate returns for a lump sum investment at the start date.

        Args:
            ticker: Stock ticker symbol
            start_date: Date of lump sum investment
            end_date: End date for evaluation
            total_amount: Total amount to invest

        Returns:
            Dictionary containing:
                - total_invested: Total amount invested (same as total_amount)
                - final_value: Final portfolio value
                - total_shares: Total shares purchased
                - annualized_return: Annualized rate of return as a percentage
                - total_return: Total return as a percentage
                - initial_price: Price per share at purchase
                - final_price: Price per share at end date
                - portfolio_values: Time series of portfolio values

        Raises:
            ValueError: If unable to calculate (invalid ticker, no data, etc.)
        """
        # Fetch stock data
        stock_data = self.stock_data_service.fetch_stock_data(
            ticker, start_date, end_date
        )

        # Find the nearest trading day for start date
        purchase_date = find_nearest_trading_day(start_date, stock_data)

        # Get the price on the purchase date
        initial_price = stock_data.loc[purchase_date, "Adj Close"]

        # Calculate shares purchased
        total_shares = total_amount / initial_price

        # Get final price
        final_price = stock_data.loc[stock_data.index[-1], "Adj Close"]

        # Calculate final value
        final_value = total_shares * final_price

        # Calculate returns
        total_return_pct = ((final_value - total_amount) / total_amount) * 100

        # Calculate annualized return
        years = calculate_years_between(start_date, end_date)
        if years > 0:
            annualized_return_pct = (
                ((final_value / total_amount) ** (1 / years)) - 1
            ) * 100
        else:
            annualized_return_pct = total_return_pct

        # Generate time series data for charting
        portfolio_values = []
        dates_series = []

        for timestamp in stock_data.index:
            if timestamp >= purchase_date:
                price_at_date = stock_data.loc[timestamp, "Adj Close"]
                portfolio_value = total_shares * price_at_date

                dates_series.append(timestamp)
                portfolio_values.append(float(portfolio_value))

        return {
            "ticker": ticker.upper(),
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
            "total_invested": float(total_amount),
            "final_value": float(final_value),
            "total_shares": float(total_shares),
            "annualized_return": float(annualized_return_pct),
            "total_return": float(total_return_pct),
            "initial_price": float(initial_price),
            "final_price": float(final_price),
            "purchase_date": purchase_date.date().isoformat(),
            "time_series": {
                "dates": [d.isoformat() for d in dates_series],
                "portfolio_values": portfolio_values,
            },
        }
