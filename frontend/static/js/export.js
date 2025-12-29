// Export functionality

/**
 * Handle CSV export
 */
async function handleExport() {
    const ticker = document.getElementById('ticker').value.trim().toUpperCase();
    const startDate = document.getElementById('start-date').value;
    const endDate = document.getElementById('end-date').value;
    const investmentAmount = document.getElementById('investment-amount').value;

    if (!ticker || !startDate || !endDate || !investmentAmount) {
        showError('Please calculate DCA returns first before exporting');
        return;
    }

    const exportBtn = document.getElementById('export-btn');
    const originalText = exportBtn.textContent;

    try {
        exportBtn.textContent = 'Exporting...';
        exportBtn.disabled = true;

        await exportToCSV(ticker, startDate, endDate, investmentAmount);

        // Show success feedback
        exportBtn.textContent = 'Exported!';
        setTimeout(() => {
            exportBtn.textContent = originalText;
        }, 2000);
    } catch (error) {
        showError('Failed to export results. Please try again.');
        exportBtn.textContent = originalText;
    } finally {
        exportBtn.disabled = false;
    }
}

// Set up export button listener
document.addEventListener('DOMContentLoaded', function () {
    const exportBtn = document.getElementById('export-btn');
    if (exportBtn) {
        exportBtn.addEventListener('click', handleExport);
    }
});
