# DCA Calculator

A web application that calculates Dollar Cost Averaging (DCA) returns for any stock ticker over any timeframe.

## Features

- Calculate DCA returns with bimonthly investments (1st and 15th of each month)
- Visualize portfolio growth over time with interactive charts
- Compare DCA strategy vs lump sum investment
- Compare DCA performance across multiple stocks
- Export results to CSV
- Calculate annualized rate of return

## Technology Stack

- **Backend**: FastAPI, Python 3.8+
- **Data Source**: Yahoo Finance (via yfinance)
- **Data Processing**: pandas, numpy
- **Frontend**: Vanilla HTML/CSS/JavaScript
- **Charts**: Plotly.js

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd DCA_calculator
```

2. Create and activate a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Copy the environment template:
```bash
cp .env.example .env
```

## Usage

1. Start the development server:
```bash
python run.py
```

2. Open your browser and navigate to:
```
http://localhost:8000
```

3. Enter a stock ticker, date range, and investment amount to calculate DCA returns

## How It Works

### Dollar Cost Averaging

The calculator assumes you invest a fixed amount on the 1st and 15th of each month. For each investment date:
- If the date falls on a weekend/holiday, the nearest previous trading day is used
- Shares are purchased at the adjusted close price for that day
- Total shares accumulate over time

### Annualized Return Calculation

```
Annualized Return = ((Final Portfolio Value / Total Amount Invested) ^ (1 / Years)) - 1
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/calculate-dca` | Calculate DCA for a single stock |
| POST | `/api/compare-lumpsum` | Compare DCA vs lump sum investment |
| POST | `/api/compare-stocks` | Compare DCA across multiple stocks |
| POST | `/api/export-csv` | Export results to CSV |
| GET | `/api/validate-ticker/{ticker}` | Validate a stock ticker |
| GET | `/api/health` | Health check |

## Project Structure

```
DCA_calculator/
├── backend/           # FastAPI backend
│   ├── api/          # API routes
│   ├── services/     # Business logic
│   ├── utils/        # Helper functions
│   ├── config.py     # Configuration
│   ├── models.py     # Pydantic models
│   └── main.py       # FastAPI application
├── frontend/         # Frontend files
│   ├── static/       # CSS and JavaScript
│   └── templates/    # HTML templates
├── data/             # Cached data
├── exports/          # CSV exports
└── run.py           # Application runner
```

## Configuration

Edit the `.env` file to customize:
- Cache duration (default: 1 hour)
- Server host and port
- Export directory location

## License

MIT

## Disclaimer

This tool is for educational and informational purposes only. It is not financial advice. Past performance does not guarantee future results. Always do your own research before making investment decisions.
