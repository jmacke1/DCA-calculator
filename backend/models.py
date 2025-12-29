"""Pydantic models for API requests and responses."""

from datetime import date
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, field_validator

from backend.utils.validation import (
    validate_ticker,
    validate_investment_amount,
    validate_ticker_list,
)


class DCARequest(BaseModel):
    """Request model for DCA calculation."""

    ticker: str = Field(..., description="Stock ticker symbol")
    start_date: date = Field(..., description="Start date for DCA period")
    end_date: date = Field(..., description="End date for DCA period")
    investment_amount: float = Field(
        ..., description="Dollar amount to invest per period", gt=0
    )

    @field_validator("ticker")
    @classmethod
    def validate_ticker_field(cls, v: str) -> str:
        return validate_ticker(v)

    @field_validator("investment_amount")
    @classmethod
    def validate_amount_field(cls, v: float) -> float:
        return validate_investment_amount(v)


class TimeSeriesData(BaseModel):
    """Time series data for charting."""

    dates: List[str] = Field(..., description="List of dates in ISO format")
    portfolio_values: List[float] = Field(..., description="Portfolio values over time")
    cumulative_invested: Optional[List[float]] = Field(
        None, description="Cumulative amount invested over time"
    )


class DCAResponse(BaseModel):
    """Response model for DCA calculation."""

    ticker: str
    start_date: str
    end_date: str
    investment_amount: float
    total_invested: float
    final_value: float
    total_shares: float
    annualized_return: float
    total_return: float
    final_price: float
    number_of_investments: int
    time_series: TimeSeriesData


class LumpSumRequest(BaseModel):
    """Request model for lump sum calculation."""

    ticker: str = Field(..., description="Stock ticker symbol")
    start_date: date = Field(..., description="Date of lump sum investment")
    end_date: date = Field(..., description="End date for evaluation")
    total_amount: float = Field(
        ..., description="Total amount to invest", gt=0
    )

    @field_validator("ticker")
    @classmethod
    def validate_ticker_field(cls, v: str) -> str:
        return validate_ticker(v)

    @field_validator("total_amount")
    @classmethod
    def validate_amount_field(cls, v: float) -> float:
        return validate_investment_amount(v)


class LumpSumResponse(BaseModel):
    """Response model for lump sum calculation."""

    ticker: str
    start_date: str
    end_date: str
    total_invested: float
    final_value: float
    total_shares: float
    annualized_return: float
    total_return: float
    initial_price: float
    final_price: float
    purchase_date: str
    time_series: TimeSeriesData


class ComparisonRequest(BaseModel):
    """Request model for DCA vs lump sum comparison."""

    ticker: str = Field(..., description="Stock ticker symbol")
    start_date: date = Field(..., description="Start date")
    end_date: date = Field(..., description="End date")
    investment_amount: float = Field(
        ...,
        description="Dollar amount to invest per period for DCA, total for lump sum",
        gt=0,
    )

    @field_validator("ticker")
    @classmethod
    def validate_ticker_field(cls, v: str) -> str:
        return validate_ticker(v)

    @field_validator("investment_amount")
    @classmethod
    def validate_amount_field(cls, v: float) -> float:
        return validate_investment_amount(v)


class ComparisonResponse(BaseModel):
    """Response model for DCA vs lump sum comparison."""

    dca_results: DCAResponse
    lump_sum_results: LumpSumResponse
    comparison: Dict[str, Any] = Field(
        ..., description="Comparison metrics between strategies"
    )


class MultiStockRequest(BaseModel):
    """Request model for multiple stock DCA comparison."""

    tickers: List[str] = Field(
        ..., description="List of stock ticker symbols", min_length=1, max_length=10
    )
    start_date: date = Field(..., description="Start date for DCA period")
    end_date: date = Field(..., description="End date for DCA period")
    investment_amount: float = Field(
        ..., description="Dollar amount to invest per period", gt=0
    )

    @field_validator("tickers")
    @classmethod
    def validate_tickers_field(cls, v: List[str]) -> List[str]:
        return validate_ticker_list(v)

    @field_validator("investment_amount")
    @classmethod
    def validate_amount_field(cls, v: float) -> float:
        return validate_investment_amount(v)


class MultiStockResponse(BaseModel):
    """Response model for multiple stock DCA comparison."""

    results: List[DCAResponse] = Field(..., description="DCA results for each ticker")
    comparison: Dict[str, Any] = Field(
        ..., description="Comparison metrics across tickers"
    )


class ErrorResponse(BaseModel):
    """Error response model."""

    error: str = Field(..., description="Error message")
    detail: Optional[str] = Field(None, description="Detailed error information")


class TickerValidationResponse(BaseModel):
    """Response model for ticker validation."""

    ticker: str
    is_valid: bool
    message: Optional[str] = None


class HealthResponse(BaseModel):
    """Response model for health check."""

    status: str
    version: str = "1.0.0"
    cache_info: Optional[Dict[str, Any]] = None
