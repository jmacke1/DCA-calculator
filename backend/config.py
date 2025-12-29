"""Configuration settings for the DCA Calculator application."""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Base directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Application settings
APP_ENV = os.getenv("APP_ENV", "development")
APP_HOST = os.getenv("APP_HOST", "0.0.0.0")
# Render provides PORT, otherwise use APP_PORT or default to 8000
APP_PORT = int(os.getenv("PORT", os.getenv("APP_PORT", "8000")))

# Cache settings
CACHE_TTL_HOURS = int(os.getenv("CACHE_TTL_HOURS", "1"))
CACHE_DIR = BASE_DIR / os.getenv("CACHE_DIR", "data/cache")

# Export settings
EXPORT_DIR = BASE_DIR / os.getenv("EXPORT_DIR", "exports")

# API rate limiting
RATE_LIMIT = int(os.getenv("RATE_LIMIT", "30"))

# Date range limits (maximum years of historical data to fetch)
MAX_YEARS_HISTORY = 30

# Investment constraints
MIN_INVESTMENT_AMOUNT = 0.01  # Minimum $0.01
MAX_INVESTMENT_AMOUNT = 1_000_000  # Maximum $1M per investment

# CORS settings
ALLOWED_ORIGINS = [
    "http://localhost:8000",
    "http://127.0.0.1:8000",
    "https://dca-calculator.onrender.com",  # Production URL
]

# In production, also allow the app to call itself
if APP_ENV == "production":
    ALLOWED_ORIGINS.append(f"https://dca-calculator.onrender.com")

# Ensure directories exist
CACHE_DIR.mkdir(parents=True, exist_ok=True)
EXPORT_DIR.mkdir(parents=True, exist_ok=True)
