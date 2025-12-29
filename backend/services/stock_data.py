"""Service for fetching stock price data from Yahoo Finance."""

from datetime import date, timedelta
from typing import Optional
import pandas as pd
import yfinance as yf

from backend.services.cache_service import CacheService


class StockDataService:
    """Service for retrieving and managing stock price data."""

    def __init__(self, cache_service: Optional[CacheService] = None):
        """
        Initialize the stock data service.

        Args:
            cache_service: Optional cache service for caching stock data
        """
        self.cache_service = cache_service or CacheService()

    def fetch_stock_data(
        self, ticker: str, start_date: date, end_date: date
    ) -> pd.DataFrame:
        """
        Fetch stock price data for a given ticker and date range.

        Args:
            ticker: Stock ticker symbol (e.g., 'AAPL', 'MSFT')
            start_date: Start date for historical data
            end_date: End date for historical data

        Returns:
            DataFrame with DatetimeIndex and columns: Open, High, Low, Close, Volume, Adj Close

        Raises:
            ValueError: If ticker is invalid or no data is available
        """
        # Normalize ticker
        ticker = ticker.upper().strip()

        # Check cache first
        cached_data = self.cache_service.get(ticker, start_date, end_date)
        if cached_data is not None:
            return cached_data

        # Fetch from Yahoo Finance
        try:
            # Add a buffer to ensure we get data for the exact dates
            buffer_start = start_date - timedelta(days=7)
            buffer_end = end_date + timedelta(days=1)

            stock = yf.Ticker(ticker)
            df = stock.history(
                start=buffer_start.strftime("%Y-%m-%d"),
                end=buffer_end.strftime("%Y-%m-%d"),
                actions=False,  # Don't include dividends/splits in separate columns
            )

            if df.empty:
                raise ValueError(f"No data available for ticker '{ticker}'")

            # Validate we have data in the requested range
            # Get timezone from the dataframe index
            tz = df.index.tz if hasattr(df.index, 'tz') else None

            df_in_range = df[
                (df.index >= pd.Timestamp(start_date, tz=tz))
                & (df.index <= pd.Timestamp(end_date, tz=tz))
            ]

            if df_in_range.empty:
                raise ValueError(
                    f"No trading data available for '{ticker}' between "
                    f"{start_date} and {end_date}"
                )

            # Use adjusted close prices (accounts for splits and dividends)
            if "Adj Close" not in df.columns and "Close" in df.columns:
                df["Adj Close"] = df["Close"]

            # Cache the data
            self.cache_service.set(ticker, start_date, end_date, df)

            return df

        except Exception as e:
            if "No data found" in str(e) or "not found" in str(e).lower():
                raise ValueError(f"Invalid ticker symbol: '{ticker}'")
            raise ValueError(f"Error fetching data for '{ticker}': {str(e)}")

    def validate_ticker(self, ticker: str) -> bool:
        """
        Validate if a ticker symbol exists.

        Args:
            ticker: Stock ticker symbol to validate

        Returns:
            True if ticker is valid, False otherwise
        """
        try:
            ticker = ticker.upper().strip()
            stock = yf.Ticker(ticker)

            # Try to get basic info - this will fail for invalid tickers
            info = stock.info

            # Check if we got meaningful data
            if not info or "symbol" not in info:
                return False

            return True

        except Exception:
            return False

    def get_latest_price(self, ticker: str) -> Optional[float]:
        """
        Get the most recent closing price for a ticker.

        Args:
            ticker: Stock ticker symbol

        Returns:
            Latest closing price, or None if unavailable
        """
        try:
            today = date.today()
            start_date = today - timedelta(days=7)  # Get last week of data

            df = self.fetch_stock_data(ticker, start_date, today)

            if not df.empty and "Adj Close" in df.columns:
                return float(df["Adj Close"].iloc[-1])

            return None

        except Exception:
            return None
