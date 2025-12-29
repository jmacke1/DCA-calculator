"""File-based caching service for stock price data."""

import hashlib
import pickle
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Optional
import pandas as pd

from backend import config


class CacheService:
    """Service for caching stock data to reduce API calls."""

    def __init__(self, cache_dir: Optional[Path] = None, ttl_hours: Optional[int] = None):
        """
        Initialize the cache service.

        Args:
            cache_dir: Directory to store cache files (defaults to config.CACHE_DIR)
            ttl_hours: Time-to-live in hours for cache entries (defaults to config.CACHE_TTL_HOURS)
        """
        self.cache_dir = cache_dir or config.CACHE_DIR
        self.ttl_hours = ttl_hours or config.CACHE_TTL_HOURS
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def _generate_cache_key(self, ticker: str, start_date: date, end_date: date) -> str:
        """
        Generate a unique cache key for a ticker and date range.

        Args:
            ticker: Stock ticker symbol
            start_date: Start date
            end_date: End date

        Returns:
            Cache key string
        """
        key_string = f"{ticker}_{start_date.isoformat()}_{end_date.isoformat()}"
        return hashlib.md5(key_string.encode()).hexdigest()

    def _get_cache_filepath(self, ticker: str, start_date: date, end_date: date) -> Path:
        """
        Get the file path for a cache entry.

        Args:
            ticker: Stock ticker symbol
            start_date: Start date
            end_date: End date

        Returns:
            Path to the cache file
        """
        cache_key = self._generate_cache_key(ticker, start_date, end_date)
        filename = f"{ticker}_{start_date.strftime('%Y%m%d')}_{end_date.strftime('%Y%m%d')}_{cache_key}.pkl"
        return self.cache_dir / filename

    def get(self, ticker: str, start_date: date, end_date: date) -> Optional[pd.DataFrame]:
        """
        Retrieve cached stock data if available and not expired.

        Args:
            ticker: Stock ticker symbol
            start_date: Start date
            end_date: End date

        Returns:
            Cached DataFrame if available and fresh, None otherwise
        """
        cache_file = self._get_cache_filepath(ticker, start_date, end_date)

        if not cache_file.exists():
            return None

        # Check if cache has expired
        file_age = datetime.now() - datetime.fromtimestamp(cache_file.stat().st_mtime)
        if file_age > timedelta(hours=self.ttl_hours):
            # Cache expired, delete it
            cache_file.unlink()
            return None

        # Load and return cached data
        try:
            with open(cache_file, "rb") as f:
                return pickle.load(f)
        except Exception:
            # If there's an error reading the cache, delete it
            cache_file.unlink()
            return None

    def set(self, ticker: str, start_date: date, end_date: date, data: pd.DataFrame) -> None:
        """
        Store stock data in the cache.

        Args:
            ticker: Stock ticker symbol
            start_date: Start date
            end_date: End date
            data: DataFrame to cache
        """
        cache_file = self._get_cache_filepath(ticker, start_date, end_date)

        try:
            with open(cache_file, "wb") as f:
                pickle.dump(data, f)
        except Exception as e:
            # If caching fails, just log and continue (don't crash the app)
            print(f"Warning: Failed to cache data for {ticker}: {e}")

    def clear_expired(self) -> int:
        """
        Remove all expired cache entries.

        Returns:
            Number of cache files deleted
        """
        deleted_count = 0
        cutoff_time = datetime.now() - timedelta(hours=self.ttl_hours)

        for cache_file in self.cache_dir.glob("*.pkl"):
            try:
                file_time = datetime.fromtimestamp(cache_file.stat().st_mtime)
                if file_time < cutoff_time:
                    cache_file.unlink()
                    deleted_count += 1
            except Exception:
                # If there's an error, try to delete the file anyway
                try:
                    cache_file.unlink()
                    deleted_count += 1
                except Exception:
                    pass

        return deleted_count

    def clear_all(self) -> int:
        """
        Clear all cache entries.

        Returns:
            Number of cache files deleted
        """
        deleted_count = 0

        for cache_file in self.cache_dir.glob("*.pkl"):
            try:
                cache_file.unlink()
                deleted_count += 1
            except Exception:
                pass

        return deleted_count

    def get_cache_size(self) -> int:
        """
        Get the total size of the cache in bytes.

        Returns:
            Total cache size in bytes
        """
        total_size = 0

        for cache_file in self.cache_dir.glob("*.pkl"):
            try:
                total_size += cache_file.stat().st_size
            except Exception:
                pass

        return total_size

    def get_cache_count(self) -> int:
        """
        Get the number of cache files.

        Returns:
            Number of cache files
        """
        return len(list(self.cache_dir.glob("*.pkl")))
