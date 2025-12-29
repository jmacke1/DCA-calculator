"""Utility functions for exporting calculation results to CSV."""

from datetime import datetime
from pathlib import Path
from typing import Dict, Any
import pandas as pd

from backend import config


def export_dca_to_csv(results: Dict[str, Any], filename: str = None) -> Path:
    """
    Export DCA calculation results to a CSV file.

    Args:
        results: Dictionary containing DCA calculation results
        filename: Optional custom filename (without extension)

    Returns:
        Path to the exported CSV file

    Raises:
        ValueError: If results are invalid
    """
    if not results or "investment_records" not in results:
        raise ValueError("Invalid DCA results for export")

    # Generate filename if not provided
    if not filename:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        ticker = results.get("ticker", "UNKNOWN")
        filename = f"dca_{ticker}_{timestamp}"

    # Ensure filename ends with .csv
    if not filename.endswith(".csv"):
        filename += ".csv"

    filepath = config.EXPORT_DIR / filename

    # Create DataFrame from investment records
    df = pd.DataFrame(results["investment_records"])

    # Add summary information at the top
    summary_df = pd.DataFrame(
        {
            "Metric": [
                "Ticker",
                "Start Date",
                "End Date",
                "Investment Amount (per period)",
                "Total Invested",
                "Final Portfolio Value",
                "Total Shares",
                "Total Return (%)",
                "Annualized Return (%)",
                "Number of Investments",
                "",  # Empty row for separation
            ],
            "Value": [
                results.get("ticker", ""),
                results.get("start_date", ""),
                results.get("end_date", ""),
                f"${results.get('investment_amount', 0):.2f}",
                f"${results.get('total_invested', 0):.2f}",
                f"${results.get('final_value', 0):.2f}",
                f"{results.get('total_shares', 0):.4f}",
                f"{results.get('total_return', 0):.2f}%",
                f"{results.get('annualized_return', 0):.2f}%",
                results.get("number_of_investments", 0),
                "",
            ],
        }
    )

    # Format the investment records DataFrame
    if not df.empty:
        df["price"] = df["price"].apply(lambda x: f"${x:.2f}")
        df["shares_purchased"] = df["shares_purchased"].apply(lambda x: f"{x:.4f}")
        df["cumulative_shares"] = df["cumulative_shares"].apply(lambda x: f"{x:.4f}")
        df["cumulative_invested"] = df["cumulative_invested"].apply(
            lambda x: f"${x:.2f}"
        )

    # Write to CSV
    with open(filepath, "w", newline="") as f:
        summary_df.to_csv(f, index=False)
        f.write("\n")  # Empty line
        df.to_csv(f, index=False)

    return filepath


def export_comparison_to_csv(
    dca_results: Dict[str, Any], lump_sum_results: Dict[str, Any], filename: str = None
) -> Path:
    """
    Export DCA vs Lump Sum comparison results to a CSV file.

    Args:
        dca_results: Dictionary containing DCA calculation results
        lump_sum_results: Dictionary containing lump sum calculation results
        filename: Optional custom filename (without extension)

    Returns:
        Path to the exported CSV file

    Raises:
        ValueError: If results are invalid
    """
    if not dca_results or not lump_sum_results:
        raise ValueError("Invalid results for comparison export")

    # Generate filename if not provided
    if not filename:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        ticker = dca_results.get("ticker", "UNKNOWN")
        filename = f"comparison_{ticker}_{timestamp}"

    # Ensure filename ends with .csv
    if not filename.endswith(".csv"):
        filename += ".csv"

    filepath = config.EXPORT_DIR / filename

    # Create comparison DataFrame
    comparison_df = pd.DataFrame(
        {
            "Metric": [
                "Ticker",
                "Start Date",
                "End Date",
                "Total Invested",
                "Final Portfolio Value",
                "Total Return (%)",
                "Annualized Return (%)",
                "Total Shares",
            ],
            "DCA Strategy": [
                dca_results.get("ticker", ""),
                dca_results.get("start_date", ""),
                dca_results.get("end_date", ""),
                f"${dca_results.get('total_invested', 0):.2f}",
                f"${dca_results.get('final_value', 0):.2f}",
                f"{dca_results.get('total_return', 0):.2f}%",
                f"{dca_results.get('annualized_return', 0):.2f}%",
                f"{dca_results.get('total_shares', 0):.4f}",
            ],
            "Lump Sum Strategy": [
                lump_sum_results.get("ticker", ""),
                lump_sum_results.get("start_date", ""),
                lump_sum_results.get("end_date", ""),
                f"${lump_sum_results.get('total_invested', 0):.2f}",
                f"${lump_sum_results.get('final_value', 0):.2f}",
                f"{lump_sum_results.get('total_return', 0):.2f}%",
                f"{lump_sum_results.get('annualized_return', 0):.2f}%",
                f"{lump_sum_results.get('total_shares', 0):.4f}",
            ],
        }
    )

    # Calculate difference
    dca_final = dca_results.get("final_value", 0)
    ls_final = lump_sum_results.get("final_value", 0)
    difference = dca_final - ls_final
    difference_pct = (difference / ls_final * 100) if ls_final > 0 else 0

    comparison_df = pd.concat(
        [
            comparison_df,
            pd.DataFrame(
                {
                    "Metric": ["", "Difference (DCA - Lump Sum)"],
                    "DCA Strategy": ["", ""],
                    "Lump Sum Strategy": [
                        "",
                        f"${difference:.2f} ({difference_pct:+.2f}%)",
                    ],
                }
            ),
        ],
        ignore_index=True,
    )

    # Write to CSV
    comparison_df.to_csv(filepath, index=False)

    return filepath


def export_multi_stock_to_csv(
    results_list: list[Dict[str, Any]], filename: str = None
) -> Path:
    """
    Export multiple stock DCA comparison results to a CSV file.

    Args:
        results_list: List of DCA calculation results for different stocks
        filename: Optional custom filename (without extension)

    Returns:
        Path to the exported CSV file

    Raises:
        ValueError: If results are invalid
    """
    if not results_list:
        raise ValueError("No results provided for export")

    # Generate filename if not provided
    if not filename:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"multi_stock_comparison_{timestamp}"

    # Ensure filename ends with .csv
    if not filename.endswith(".csv"):
        filename += ".csv"

    filepath = config.EXPORT_DIR / filename

    # Create comparison DataFrame
    data = {
        "Ticker": [],
        "Start Date": [],
        "End Date": [],
        "Investment Amount": [],
        "Total Invested": [],
        "Final Value": [],
        "Total Return (%)": [],
        "Annualized Return (%)": [],
        "Total Shares": [],
    }

    for result in results_list:
        data["Ticker"].append(result.get("ticker", ""))
        data["Start Date"].append(result.get("start_date", ""))
        data["End Date"].append(result.get("end_date", ""))
        data["Investment Amount"].append(
            f"${result.get('investment_amount', 0):.2f}"
        )
        data["Total Invested"].append(f"${result.get('total_invested', 0):.2f}")
        data["Final Value"].append(f"${result.get('final_value', 0):.2f}")
        data["Total Return (%)"].append(f"{result.get('total_return', 0):.2f}%")
        data["Annualized Return (%)"].append(
            f"{result.get('annualized_return', 0):.2f}%"
        )
        data["Total Shares"].append(f"{result.get('total_shares', 0):.4f}")

    df = pd.DataFrame(data)

    # Write to CSV
    df.to_csv(filepath, index=False)

    return filepath
