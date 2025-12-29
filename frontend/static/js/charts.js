// Chart rendering functions using Plotly.js

/**
 * Render portfolio growth chart
 */
function renderPortfolioChart(results) {
    const { time_series, ticker } = results;

    // Calculate percentage returns from cumulative invested
    const percentReturns = time_series.portfolio_values.map((val, i) => {
        const invested = time_series.cumulative_invested[i];
        return invested > 0 ? ((val - invested) / invested) * 100 : 0;
    });

    const portfolioTrace = {
        x: time_series.dates,
        y: time_series.portfolio_values,
        type: 'scatter',
        mode: 'lines',
        name: 'Portfolio Value',
        line: {
            color: '#2563eb',
            width: 3,
        },
        yaxis: 'y1',
        hovertemplate: '$%{y:,.2f}<extra></extra>',
    };

    const investedTrace = {
        x: time_series.dates,
        y: time_series.cumulative_invested,
        type: 'scatter',
        mode: 'lines',
        name: 'Amount Invested',
        line: {
            color: '#64748b',
            width: 2,
            dash: 'dash',
        },
        yaxis: 'y1',
        hovertemplate: '$%{y:,.2f}<extra></extra>',
    };

    const returnTrace = {
        x: time_series.dates,
        y: percentReturns,
        type: 'scatter',
        mode: 'lines',
        name: 'Return %',
        line: {
            color: '#10b981',
            width: 2,
        },
        yaxis: 'y2',
        hovertemplate: '%{y:,.1f}%<extra></extra>',
    };

    const data = [investedTrace, portfolioTrace, returnTrace];

    const layout = {
        title: {
            text: `${ticker} - DCA Performance (Bimonthly: 1st & 15th)`,
            font: { size: 16, color: '#1e293b' },
        },
        xaxis: {
            title: 'Date',
            gridcolor: '#e2e8f0',
            showgrid: true,
        },
        yaxis: {
            title: 'Portfolio Value ($)',
            gridcolor: '#e2e8f0',
            showgrid: true,
            tickformat: '$,.0f',
            side: 'left',
        },
        yaxis2: {
            title: 'Return (%)',
            titlefont: { color: '#10b981' },
            tickfont: { color: '#10b981' },
            overlaying: 'y',
            side: 'right',
            showgrid: false,
            ticksuffix: '%',
        },
        hovermode: 'x unified',
        plot_bgcolor: '#f8fafc',
        paper_bgcolor: '#ffffff',
        margin: { l: 60, r: 60, t: 60, b: 60 },
        legend: {
            x: 0,
            y: 1.15,
            orientation: 'h',
            bgcolor: 'rgba(255, 255, 255, 0.8)',
            bordercolor: '#e2e8f0',
            borderwidth: 1,
        },
    };

    const config = {
        responsive: true,
        displayModeBar: true,
        displaylogo: false,
        modeBarButtonsToRemove: ['pan2d', 'lasso2d', 'select2d'],
    };

    Plotly.newPlot('portfolio-chart', data, layout, config);
}

/**
 * Render comparison chart (DCA vs Lump Sum)
 */
function renderComparisonChart(dcaResults, lumpSumResults) {
    // Calculate percentage returns from invested amounts
    const dcaPercentReturns = dcaResults.time_series.portfolio_values.map((val, i) => {
        const invested = dcaResults.time_series.cumulative_invested[i];
        return invested > 0 ? ((val - invested) / invested) * 100 : 0;
    });

    const lsInvested = lumpSumResults.total_invested;
    const lsPercentReturns = lumpSumResults.time_series.portfolio_values.map(val => {
        return ((val - lsInvested) / lsInvested) * 100;
    });

    const dcaTrace = {
        x: dcaResults.time_series.dates,
        y: dcaPercentReturns,
        type: 'scatter',
        mode: 'lines',
        name: `DCA (${dcaResults.annualized_return.toFixed(1)}% annual)`,
        line: {
            color: '#2563eb',
            width: 3,
        },
        hovertemplate: 'DCA: %{y:,.1f}%<extra></extra>',
    };

    const lumpSumTrace = {
        x: lumpSumResults.time_series.dates,
        y: lsPercentReturns,
        type: 'scatter',
        mode: 'lines',
        name: `Lump Sum (${lumpSumResults.annualized_return.toFixed(1)}% annual)`,
        line: {
            color: '#10b981',
            width: 3,
        },
        hovertemplate: 'Lump Sum: %{y:,.1f}%<extra></extra>',
    };

    const data = [dcaTrace, lumpSumTrace];

    const layout = {
        title: {
            text: `${dcaResults.ticker} - DCA vs Lump Sum: % Return from Invested Capital`,
            font: { size: 16, color: '#1e293b' },
        },
        xaxis: {
            title: 'Date',
            gridcolor: '#e2e8f0',
            showgrid: true,
        },
        yaxis: {
            title: 'Return (%)',
            gridcolor: '#e2e8f0',
            showgrid: true,
            ticksuffix: '%',
            zeroline: true,
            zerolinecolor: '#94a3b8',
            zerolinewidth: 2,
        },
        hovermode: 'x unified',
        plot_bgcolor: '#f8fafc',
        paper_bgcolor: '#ffffff',
        margin: { l: 60, r: 40, t: 60, b: 60 },
        legend: {
            x: 0,
            y: 1.15,
            orientation: 'h',
            bgcolor: 'rgba(255, 255, 255, 0.8)',
            bordercolor: '#e2e8f0',
            borderwidth: 1,
        },
    };

    const config = {
        responsive: true,
        displayModeBar: true,
        displaylogo: false,
        modeBarButtonsToRemove: ['pan2d', 'lasso2d', 'select2d'],
    };

    Plotly.newPlot('comparison-chart', data, layout, config);
}

/**
 * Render multi-stock comparison chart
 */
function renderMultiStockChart(resultsArray) {
    const traces = resultsArray.map((result, index) => {
        const colors = ['#2563eb', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6'];
        const color = colors[index % colors.length];

        return {
            x: result.time_series.dates,
            y: result.time_series.portfolio_values,
            type: 'scatter',
            mode: 'lines',
            name: result.ticker,
            line: {
                color: color,
                width: 2,
            },
        };
    });

    const layout = {
        title: {
            text: 'Multi-Stock DCA Comparison',
            font: { size: 18, color: '#1e293b' },
        },
        xaxis: {
            title: 'Date',
            gridcolor: '#e2e8f0',
            showgrid: true,
        },
        yaxis: {
            title: 'Portfolio Value ($)',
            gridcolor: '#e2e8f0',
            showgrid: true,
            tickformat: '$,.0f',
        },
        hovermode: 'x unified',
        plot_bgcolor: '#f8fafc',
        paper_bgcolor: '#ffffff',
        margin: { l: 60, r: 40, t: 60, b: 60 },
        legend: {
            x: 0,
            y: 1,
            bgcolor: 'rgba(255, 255, 255, 0.8)',
            bordercolor: '#e2e8f0',
            borderwidth: 1,
        },
    };

    const config = {
        responsive: true,
        displayModeBar: true,
        displaylogo: false,
        modeBarButtonsToRemove: ['pan2d', 'lasso2d', 'select2d'],
    };

    Plotly.newPlot('multi-stock-chart', traces, layout, config);
}
