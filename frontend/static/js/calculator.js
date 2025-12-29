// Calculator form handling and results display

let currentResults = null;

/**
 * Format a number as currency
 */
function formatCurrency(value) {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD',
        minimumFractionDigits: 2,
    }).format(value);
}

/**
 * Format a number as percentage
 */
function formatPercentage(value) {
    const formatted = value.toFixed(2);
    const className = value >= 0 ? 'positive' : 'negative';
    return `<span class="${className}">${value >= 0 ? '+' : ''}${formatted}%</span>`;
}

/**
 * Show loading state on button
 */
function setButtonLoading(button, isLoading) {
    const btnText = button.querySelector('.btn-text');
    const btnLoader = button.querySelector('.btn-loader');

    if (isLoading) {
        btnText.style.display = 'none';
        btnLoader.style.display = 'inline-block';
        button.disabled = true;
    } else {
        btnText.style.display = 'inline';
        btnLoader.style.display = 'none';
        button.disabled = false;
    }
}

/**
 * Show error modal
 */
function showError(message) {
    const modal = document.getElementById('error-modal');
    const errorMessage = document.getElementById('error-message');

    errorMessage.textContent = message;
    modal.style.display = 'flex';
}

/**
 * Close error modal
 */
function closeErrorModal() {
    const modal = document.getElementById('error-modal');
    modal.style.display = 'none';
}

// Make closeErrorModal globally accessible
window.closeErrorModal = closeErrorModal;

/**
 * Display DCA calculation results
 */
function displayResults(results) {
    currentResults = results;

    // Update summary cards
    document.getElementById('total-invested').textContent = formatCurrency(results.total_invested);
    document.getElementById('final-value').textContent = formatCurrency(results.final_value);
    document.getElementById('total-return').innerHTML = formatPercentage(results.total_return);
    document.getElementById('annualized-return').innerHTML = formatPercentage(results.annualized_return);

    // Show results section
    document.getElementById('results-section').style.display = 'block';

    // Hide comparison section
    document.getElementById('comparison-section').style.display = 'none';

    // Render chart
    renderPortfolioChart(results);

    // Scroll to results
    document.getElementById('results-section').scrollIntoView({ behavior: 'smooth' });
}

/**
 * Display comparison results (DCA vs Lump Sum)
 */
function displayComparison(comparisonData) {
    const { dca_results, lump_sum_results, comparison } = comparisonData;

    // Update DCA summary
    displayResults(dca_results);

    // Update comparison cards
    document.getElementById('dca-final-value').textContent = formatCurrency(dca_results.final_value);
    document.getElementById('dca-return').innerHTML = formatPercentage(dca_results.annualized_return) + ' annualized';

    document.getElementById('ls-final-value').textContent = formatCurrency(lump_sum_results.final_value);
    document.getElementById('ls-return').innerHTML = formatPercentage(lump_sum_results.annualized_return) + ' annualized';

    document.getElementById('better-strategy').textContent = comparison.better_strategy;
    document.getElementById('strategy-difference').innerHTML =
        formatCurrency(Math.abs(comparison.difference_amount)) + ' difference (' +
        formatPercentage(comparison.difference_percentage).replace('<span class="', '<span style="color: inherit;" class="').replace('</span>', '') + ')';

    // Show comparison section
    document.getElementById('comparison-section').style.display = 'block';

    // Render comparison chart
    renderComparisonChart(dca_results, lump_sum_results);
}

/**
 * Handle DCA form submission
 */
async function handleCalculate(event) {
    event.preventDefault();

    const ticker = document.getElementById('ticker').value.trim().toUpperCase();
    const startDate = document.getElementById('start-date').value;
    const endDate = document.getElementById('end-date').value;
    const investmentAmount = document.getElementById('investment-amount').value;

    const calculateBtn = document.getElementById('calculate-btn');

    try {
        setButtonLoading(calculateBtn, true);

        const results = await calculateDCA(ticker, startDate, endDate, investmentAmount);
        displayResults(results);
    } catch (error) {
        showError(error.message || 'Failed to calculate DCA returns. Please check your inputs and try again.');
    } finally {
        setButtonLoading(calculateBtn, false);
    }
}

/**
 * Handle comparison (DCA vs Lump Sum)
 */
async function handleCompareLumpSum() {
    const ticker = document.getElementById('ticker').value.trim().toUpperCase();
    const startDate = document.getElementById('start-date').value;
    const endDate = document.getElementById('end-date').value;
    const investmentAmount = document.getElementById('investment-amount').value;

    if (!ticker || !startDate || !endDate || !investmentAmount) {
        showError('Please fill in all fields first');
        return;
    }

    const compareBtn = document.getElementById('compare-lumpsum-btn');

    try {
        setButtonLoading(compareBtn, true);

        const results = await compareLumpSum(ticker, startDate, endDate, investmentAmount);
        displayComparison(results);
    } catch (error) {
        showError(error.message || 'Failed to compare strategies. Please try again.');
    } finally {
        setButtonLoading(compareBtn, false);
    }
}

/**
 * Validate form inputs
 */
function validateForm() {
    const ticker = document.getElementById('ticker').value.trim();
    const startDate = document.getElementById('start-date').value;
    const endDate = document.getElementById('end-date').value;
    const investmentAmount = parseFloat(document.getElementById('investment-amount').value);

    let isValid = true;

    // Validate ticker
    if (!ticker || ticker.length === 0) {
        document.getElementById('ticker-validation').textContent = 'Ticker symbol is required';
        isValid = false;
    } else {
        document.getElementById('ticker-validation').textContent = '';
    }

    // Validate dates
    if (startDate && endDate && new Date(startDate) >= new Date(endDate)) {
        showError('Start date must be before end date');
        isValid = false;
    }

    // Validate investment amount
    if (investmentAmount && investmentAmount < 0.01) {
        showError('Investment amount must be at least $0.01');
        isValid = false;
    }

    return isValid;
}

// Set up form event listeners
document.addEventListener('DOMContentLoaded', function () {
    const form = document.getElementById('dca-form');
    const compareLumpSumBtn = document.getElementById('compare-lumpsum-btn');

    form.addEventListener('submit', handleCalculate);
    compareLumpSumBtn.addEventListener('click', handleCompareLumpSum);

    // Set default dates (last 5 years)
    const endDate = new Date();
    const startDate = new Date();
    startDate.setFullYear(endDate.getFullYear() - 5);

    document.getElementById('end-date').valueAsDate = endDate;
    document.getElementById('start-date').valueAsDate = startDate;

    // Input validation
    document.getElementById('ticker').addEventListener('blur', function () {
        const ticker = this.value.trim();
        if (ticker) {
            this.value = ticker.toUpperCase();
        }
    });
});
