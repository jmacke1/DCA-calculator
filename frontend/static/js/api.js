// API Client for DCA Calculator

const API_BASE = '/api';

/**
 * Generic API request function
 */
async function apiRequest(endpoint, method = 'GET', body = null) {
    const options = {
        method,
        headers: {
            'Content-Type': 'application/json',
        },
    };

    if (body) {
        options.body = JSON.stringify(body);
    }

    try {
        const response = await fetch(`${API_BASE}${endpoint}`, options);

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'API request failed');
        }

        return await response.json();
    } catch (error) {
        console.error('API Error:', error);
        throw error;
    }
}

/**
 * Calculate DCA returns for a single stock
 */
async function calculateDCA(ticker, startDate, endDate, investmentAmount) {
    return await apiRequest('/calculate-dca', 'POST', {
        ticker,
        start_date: startDate,
        end_date: endDate,
        investment_amount: parseFloat(investmentAmount),
    });
}

/**
 * Compare DCA vs Lump Sum investment strategies
 */
async function compareLumpSum(ticker, startDate, endDate, investmentAmount) {
    return await apiRequest('/compare-lumpsum', 'POST', {
        ticker,
        start_date: startDate,
        end_date: endDate,
        investment_amount: parseFloat(investmentAmount),
    });
}

/**
 * Compare DCA performance across multiple stocks
 */
async function compareStocks(tickers, startDate, endDate, investmentAmount) {
    return await apiRequest('/compare-stocks', 'POST', {
        tickers,
        start_date: startDate,
        end_date: endDate,
        investment_amount: parseFloat(investmentAmount),
    });
}

/**
 * Validate a ticker symbol
 */
async function validateTicker(ticker) {
    return await apiRequest(`/validate-ticker/${ticker}`, 'GET');
}

/**
 * Check API health
 */
async function checkHealth() {
    return await apiRequest('/health', 'GET');
}

/**
 * Export DCA results to CSV
 */
async function exportToCSV(ticker, startDate, endDate, investmentAmount) {
    const params = new URLSearchParams({
        ticker,
        start_date: startDate,
        end_date: endDate,
        investment_amount: investmentAmount,
    });

    try {
        const response = await fetch(`${API_BASE}/export-csv?${params}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                ticker,
                start_date: startDate,
                end_date: endDate,
                investment_amount: parseFloat(investmentAmount),
            }),
        });

        if (!response.ok) {
            throw new Error('Export failed');
        }

        // Create download link
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `dca_${ticker}_${new Date().toISOString().split('T')[0]}.csv`;
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
        document.body.removeChild(a);
    } catch (error) {
        console.error('Export Error:', error);
        throw error;
    }
}
