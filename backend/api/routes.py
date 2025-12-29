"""API routes for the DCA Calculator."""

from fastapi import APIRouter, HTTPException, Response
from fastapi.responses import FileResponse
from typing import List

from backend.models import (
    DCARequest,
    DCAResponse,
    LumpSumRequest,
    LumpSumResponse,
    ComparisonRequest,
    ComparisonResponse,
    MultiStockRequest,
    MultiStockResponse,
    TickerValidationResponse,
    HealthResponse,
    ErrorResponse,
    TimeSeriesData,
)
from backend.services.dca_calculator import DCACalculatorService
from backend.services.lump_sum_calculator import LumpSumCalculatorService
from backend.services.stock_data import StockDataService
from backend.services.cache_service import CacheService
from backend.utils.date_utils import validate_date_range, generate_dca_dates
from backend.utils.export import (
    export_dca_to_csv,
    export_comparison_to_csv,
    export_multi_stock_to_csv,
)

router = APIRouter(prefix="/api", tags=["api"])

# Initialize services
cache_service = CacheService()
stock_data_service = StockDataService(cache_service)
dca_calculator = DCACalculatorService(stock_data_service)
lump_sum_calculator = LumpSumCalculatorService(stock_data_service)


@router.post("/calculate-dca", response_model=DCAResponse)
async def calculate_dca(request: DCARequest):
    """
    Calculate DCA returns for a single stock.

    This endpoint calculates the returns for dollar-cost averaging into a stock
    over a specified period, with bimonthly (1st and 15th) equal investments.
    """
    try:
        # Validate date range
        validate_date_range(request.start_date, request.end_date)

        # Calculate DCA
        results = dca_calculator.calculate_dca(
            ticker=request.ticker,
            start_date=request.start_date,
            end_date=request.end_date,
            investment_amount=request.investment_amount,
        )

        # Convert to response model
        return DCAResponse(
            ticker=results["ticker"],
            start_date=results["start_date"],
            end_date=results["end_date"],
            investment_amount=results["investment_amount"],
            total_invested=results["total_invested"],
            final_value=results["final_value"],
            total_shares=results["total_shares"],
            annualized_return=results["annualized_return"],
            total_return=results["total_return"],
            final_price=results["final_price"],
            number_of_investments=results["number_of_investments"],
            time_series=TimeSeriesData(**results["time_series"]),
        )

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.post("/compare-lumpsum", response_model=ComparisonResponse)
async def compare_lumpsum(request: ComparisonRequest):
    """
    Compare DCA strategy vs lump sum investment.

    Calculates returns for both DCA (bimonthly investments) and lump sum
    (investing all at once at start date) strategies for comparison.
    """
    try:
        # Validate date range
        validate_date_range(request.start_date, request.end_date)

        # Calculate number of DCA investments to determine total lump sum amount
        dca_dates = generate_dca_dates(request.start_date, request.end_date)
        total_lump_sum = request.investment_amount * len(dca_dates)

        # Calculate DCA
        dca_results = dca_calculator.calculate_dca(
            ticker=request.ticker,
            start_date=request.start_date,
            end_date=request.end_date,
            investment_amount=request.investment_amount,
        )

        # Calculate lump sum
        lump_sum_results = lump_sum_calculator.calculate_lump_sum(
            ticker=request.ticker,
            start_date=request.start_date,
            end_date=request.end_date,
            total_amount=total_lump_sum,
        )

        # Calculate comparison metrics
        difference = dca_results["final_value"] - lump_sum_results["final_value"]
        difference_pct = (
            (difference / lump_sum_results["final_value"] * 100)
            if lump_sum_results["final_value"] > 0
            else 0
        )

        comparison = {
            "difference_amount": float(difference),
            "difference_percentage": float(difference_pct),
            "better_strategy": "DCA" if difference > 0 else "Lump Sum",
            "dca_advantage": difference > 0,
        }

        return ComparisonResponse(
            dca_results=DCAResponse(
                ticker=dca_results["ticker"],
                start_date=dca_results["start_date"],
                end_date=dca_results["end_date"],
                investment_amount=dca_results["investment_amount"],
                total_invested=dca_results["total_invested"],
                final_value=dca_results["final_value"],
                total_shares=dca_results["total_shares"],
                annualized_return=dca_results["annualized_return"],
                total_return=dca_results["total_return"],
                final_price=dca_results["final_price"],
                number_of_investments=dca_results["number_of_investments"],
                time_series=TimeSeriesData(**dca_results["time_series"]),
            ),
            lump_sum_results=LumpSumResponse(
                ticker=lump_sum_results["ticker"],
                start_date=lump_sum_results["start_date"],
                end_date=lump_sum_results["end_date"],
                total_invested=lump_sum_results["total_invested"],
                final_value=lump_sum_results["final_value"],
                total_shares=lump_sum_results["total_shares"],
                annualized_return=lump_sum_results["annualized_return"],
                total_return=lump_sum_results["total_return"],
                initial_price=lump_sum_results["initial_price"],
                final_price=lump_sum_results["final_price"],
                purchase_date=lump_sum_results["purchase_date"],
                time_series=TimeSeriesData(**lump_sum_results["time_series"]),
            ),
            comparison=comparison,
        )

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.post("/compare-stocks", response_model=MultiStockResponse)
async def compare_stocks(request: MultiStockRequest):
    """
    Compare DCA performance across multiple stocks.

    Calculates DCA returns for multiple tickers using the same parameters,
    allowing for performance comparison.
    """
    try:
        # Validate date range
        validate_date_range(request.start_date, request.end_date)

        results_list = []
        errors = {}

        # Calculate DCA for each ticker
        for ticker in request.tickers:
            try:
                result = dca_calculator.calculate_dca(
                    ticker=ticker,
                    start_date=request.start_date,
                    end_date=request.end_date,
                    investment_amount=request.investment_amount,
                )
                results_list.append(result)
            except Exception as e:
                errors[ticker] = str(e)

        if not results_list:
            raise ValueError(
                f"Failed to calculate DCA for all tickers. Errors: {errors}"
            )

        # Convert to response models
        dca_responses = [
            DCAResponse(
                ticker=r["ticker"],
                start_date=r["start_date"],
                end_date=r["end_date"],
                investment_amount=r["investment_amount"],
                total_invested=r["total_invested"],
                final_value=r["final_value"],
                total_shares=r["total_shares"],
                annualized_return=r["annualized_return"],
                total_return=r["total_return"],
                final_price=r["final_price"],
                number_of_investments=r["number_of_investments"],
                time_series=TimeSeriesData(**r["time_series"]),
            )
            for r in results_list
        ]

        # Find best and worst performers
        best_return = max(results_list, key=lambda x: x["annualized_return"])
        worst_return = min(results_list, key=lambda x: x["annualized_return"])

        comparison = {
            "best_performer": {
                "ticker": best_return["ticker"],
                "annualized_return": best_return["annualized_return"],
                "final_value": best_return["final_value"],
            },
            "worst_performer": {
                "ticker": worst_return["ticker"],
                "annualized_return": worst_return["annualized_return"],
                "final_value": worst_return["final_value"],
            },
            "average_return": sum(r["annualized_return"] for r in results_list)
            / len(results_list),
            "errors": errors if errors else None,
        }

        return MultiStockResponse(results=dca_responses, comparison=comparison)

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.post("/export-csv")
async def export_csv(request: DCARequest):
    """
    Export DCA calculation results to CSV.

    Calculates DCA and returns a downloadable CSV file with the results.
    """
    try:
        # Validate date range
        validate_date_range(request.start_date, request.end_date)

        # Calculate DCA
        results = dca_calculator.calculate_dca(
            ticker=request.ticker,
            start_date=request.start_date,
            end_date=request.end_date,
            investment_amount=request.investment_amount,
        )

        # Export to CSV
        filepath = export_dca_to_csv(results)

        # Return file
        return FileResponse(
            path=filepath,
            media_type="text/csv",
            filename=filepath.name,
        )

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.get("/validate-ticker/{ticker}", response_model=TickerValidationResponse)
async def validate_ticker(ticker: str):
    """
    Validate if a ticker symbol exists.

    Checks if the provided ticker symbol is valid and has data available.
    """
    try:
        is_valid = stock_data_service.validate_ticker(ticker)

        return TickerValidationResponse(
            ticker=ticker.upper(),
            is_valid=is_valid,
            message="Valid ticker" if is_valid else "Invalid or unknown ticker symbol",
        )

    except Exception as e:
        return TickerValidationResponse(
            ticker=ticker.upper(),
            is_valid=False,
            message=f"Error validating ticker: {str(e)}",
        )


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """
    Health check endpoint.

    Returns the status of the application and cache information.
    """
    try:
        cache_info = {
            "cache_count": cache_service.get_cache_count(),
            "cache_size_bytes": cache_service.get_cache_size(),
        }

        return HealthResponse(status="healthy", cache_info=cache_info)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Health check failed: {str(e)}")
