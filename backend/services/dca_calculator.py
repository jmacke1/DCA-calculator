"""Service for calculating Dollar Cost Averaging (DCA) returns."""

from datetime import date
from typing import Dict, List, Any
import pandas as pd

from backend.services.stock_data import StockDataService
from backend.utils.date_utils import (
    generate_dca_dates,
    find_nearest_trading_day,
    calculate_years_between,
)


class DCACalculatorService:
    """Service for calculating DCA investment returns."""

    def __init__(self, stock_data_service: StockDataService = None):
        """
        Initialize the DCA calculator service.

        Args:
            stock_data_service: Service for fetching stock data
        """
        self.stock_data_service = stock_data_service or StockDataService()

    def calculate_dca(
        self, ticker: str, start_date: date, end_date: date, investment_amount: float
    ) -> Dict[str, Any]:
        """
        Calculate DCA returns for a stock over a given period.

        Assumes bimonthly investments (1st and 15th of each month) with equal
        dollar-denominated amounts.

        Args:
            ticker: Stock ticker symbol
            start_date: Start date for DCA period
            end_date: End date for DCA period
            investment_amount: Dollar amount to invest per period

        Returns:
            Dictionary containing:
                - total_invested: Total amount invested over the period
                - final_value: Final portfolio value
                - total_shares: Total shares accumulated
                - annualized_return: Annualized rate of return as a percentage
                - total_return: Total return as a percentage
                - investment_dates: List of dates when investments were made
                - portfolio_values: Time series of portfolio values
                - cumulative_invested: Time series of cumulative amount invested

        Raises:
            ValueError: If unable to calculate DCA (invalid ticker, no data, etc.)
        """
        # Fetch stock data
        stock_data = self.stock_data_service.fetch_stock_data(
            ticker, start_date, end_date
        )

        # Generate investment dates (1st and 15th of each month)
        investment_dates = generate_dca_dates(start_date, end_date)

        if not investment_dates:
            raise ValueError("No valid investment dates in the specified range")

        # Track investments
        total_shares = 0.0
        total_invested = 0.0
        investment_records = []

        # Calculate shares purchased on each investment date
        for inv_date in investment_dates:
            try:
                # Find the nearest trading day
                trading_day = find_nearest_trading_day(inv_date, stock_data)

                # Get the price on that day
                price = stock_data.loc[trading_day, "Adj Close"]

                # Calculate shares purchased
                shares_purchased = investment_amount / price

                # Update totals
                total_shares += shares_purchased
                total_invested += investment_amount

                # Record this investment
                investment_records.append(
                    {
                        "date": inv_date,
                        "trading_date": trading_day.date(),
                        "price": float(price),
                        "shares_purchased": float(shares_purchased),
                        "cumulative_shares": float(total_shares),
                        "cumulative_invested": float(total_invested),
                    }
                )

            except ValueError as e:
                # Skip this date if no trading data available
                print(f"Warning: Skipping {inv_date}: {e}")
                continue

        if not investment_records:
            raise ValueError("No successful investments could be made in the date range")

        # Calculate final portfolio value
        final_price = stock_data.loc[stock_data.index[-1], "Adj Close"]
        final_value = total_shares * final_price

        # Calculate returns
        total_return_pct = ((final_value - total_invested) / total_invested) * 100

        # Calculate annualized return
        years = calculate_years_between(start_date, end_date)
        if years > 0:
            annualized_return_pct = (
                ((final_value / total_invested) ** (1 / years)) - 1
            ) * 100
        else:
            annualized_return_pct = total_return_pct

        # Generate time series data for charting
        portfolio_values = []
        cumulative_invested_series = []
        dates_series = []

        for record in investment_records:
            # Get timezone from stock data
            tz = stock_data.index.tz if hasattr(stock_data.index, 'tz') else None
            record_date = pd.Timestamp(record["trading_date"], tz=tz)
            record_shares = record["cumulative_shares"]
            record_invested = record["cumulative_invested"]

            # Get all dates from this investment forward
            future_dates = stock_data.index[stock_data.index >= record_date]

            for future_date in future_dates:
                if future_date not in dates_series:
                    price_at_date = stock_data.loc[future_date, "Adj Close"]
                    portfolio_value = record_shares * price_at_date

                    dates_series.append(future_date)
                    portfolio_values.append(float(portfolio_value))
                    cumulative_invested_series.append(float(record_invested))

        return {
            "ticker": ticker.upper(),
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
            "investment_amount": float(investment_amount),
            "total_invested": float(total_invested),
            "final_value": float(final_value),
            "total_shares": float(total_shares),
            "annualized_return": float(annualized_return_pct),
            "total_return": float(total_return_pct),
            "final_price": float(final_price),
            "number_of_investments": len(investment_records),
            "investment_records": investment_records,
            "time_series": {
                "dates": [d.isoformat() for d in dates_series],
                "portfolio_values": portfolio_values,
                "cumulative_invested": cumulative_invested_series,
            },
        }
