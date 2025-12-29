// Main application initialization and global utilities

/**
 * Initialize the application
 */
function initializeApp() {
    console.log('DCA Calculator initialized');

    // Check API health on load
    checkHealth()
        .then(health => {
            console.log('API Status:', health.status);
            console.log('Cache Info:', health.cache_info);
        })
        .catch(error => {
            console.warn('API health check failed:', error);
        });

    // Add keyboard shortcuts
    document.addEventListener('keydown', handleKeyboardShortcuts);

    // Handle window resize for responsive charts
    window.addEventListener('resize', handleWindowResize);

    // Close modal on escape key
    document.addEventListener('keydown', function (event) {
        if (event.key === 'Escape') {
            closeErrorModal();
        }
    });

    // Close modal on background click
    const modal = document.getElementById('error-modal');
    if (modal) {
        modal.addEventListener('click', function (event) {
            if (event.target === modal) {
                closeErrorModal();
            }
        });
    }
}

/**
 * Handle keyboard shortcuts
 */
function handleKeyboardShortcuts(event) {
    // Cmd/Ctrl + Enter to submit form
    if ((event.metaKey || event.ctrlKey) && event.key === 'Enter') {
        event.preventDefault();
        const form = document.getElementById('dca-form');
        form.dispatchEvent(new Event('submit', { cancelable: true, bubbles: true }));
    }

    // Cmd/Ctrl + E to export
    if ((event.metaKey || event.ctrlKey) && event.key === 'e') {
        event.preventDefault();
        const exportBtn = document.getElementById('export-btn');
        if (exportBtn && exportBtn.style.display !== 'none') {
            exportBtn.click();
        }
    }
}

/**
 * Handle window resize for responsive charts
 */
function handleWindowResize() {
    // Debounce resize events
    clearTimeout(window.resizeTimeout);
    window.resizeTimeout = setTimeout(() => {
        // Relayout charts if they exist
        const charts = ['portfolio-chart', 'comparison-chart', 'multi-stock-chart'];
        charts.forEach(chartId => {
            const chart = document.getElementById(chartId);
            if (chart && chart.data) {
                Plotly.Plots.resize(chartId);
            }
        });
    }, 250);
}

/**
 * Show a temporary toast notification
 */
function showToast(message, type = 'info') {
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.textContent = message;
    toast.style.cssText = `
        position: fixed;
        bottom: 20px;
        right: 20px;
        background: ${type === 'error' ? '#ef4444' : '#10b981'};
        color: white;
        padding: 15px 20px;
        border-radius: 8px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        z-index: 1001;
        animation: slideIn 0.3s ease;
    `;

    document.body.appendChild(toast);

    setTimeout(() => {
        toast.style.animation = 'slideOut 0.3s ease';
        setTimeout(() => {
            document.body.removeChild(toast);
        }, 300);
    }, 3000);
}

/**
 * Format date for display
 */
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
    });
}

/**
 * Validate browser compatibility
 */
function checkBrowserCompatibility() {
    // Check for required features
    const requiredFeatures = {
        fetch: typeof fetch !== 'undefined',
        promise: typeof Promise !== 'undefined',
        arrow: (() => true)() === true,
    };

    const isCompatible = Object.values(requiredFeatures).every(feature => feature);

    if (!isCompatible) {
        console.warn('Browser may not be fully compatible with DCA Calculator');
        showError(
            'Your browser may not support all features. Please use a modern browser like Chrome, Firefox, or Safari.'
        );
    }

    return isCompatible;
}

// Initialize app when DOM is ready
document.addEventListener('DOMContentLoaded', function () {
    checkBrowserCompatibility();
    initializeApp();
});

// Add CSS animations
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from {
            transform: translateX(100%);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }

    @keyframes slideOut {
        from {
            transform: translateX(0);
            opacity: 1;
        }
        to {
            transform: translateX(100%);
            opacity: 0;
        }
    }
`;
document.head.appendChild(style);
