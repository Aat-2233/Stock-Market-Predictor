/* ===================================================
   StockPredict AI — Main Scripts
   =================================================== */

let lastPredictionData = null;
let lastTicker = null;

/* ===================================================
   Quick Select Ticker
   =================================================== */
function quickSelect(ticker) {
    document.getElementById('ticker-input').value = ticker;
    handlePredict();
}

/* ===================================================
   Main Predict Function
   =================================================== */
async function handlePredict() {
    const ticker = document.getElementById('ticker-input').value.trim().toUpperCase();
    const token  = localStorage.getItem('access_token');

    if (!ticker) {
        showError('Please enter a stock ticker symbol.');
        return;
    }

    if (!token) {
        window.location.href = '/login';
        return;
    }

    // Loading state
    const btn     = document.getElementById('predict-btn');
    const btnText = document.getElementById('btn-text');
    btn.disabled  = true;
    btnText.innerHTML = '<span class="spinner"></span> Predicting...';

    hideError();
    hideResults();

    try {
        const res = await fetch('/api/predict', {
            method: 'POST',
            headers: {
                'Content-Type':  'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify({ ticker })
        });

        const data = await res.json();

        if (!res.ok) {
            if (res.status === 401) {
                localStorage.removeItem('access_token');
                window.location.href = '/login';
                return;
            }
            showError(data.error || 'Prediction failed. Please try again.');
            return;
        }

        lastPredictionData = data;
        lastTicker = ticker;

        displayResults(data);

    } catch (err) {
        showError('Network error. Please check your connection.');
        console.error(err);
    } finally {
        btn.disabled = false;
        btnText.innerHTML = '🚀 Predict';
    }
}

/* ===================================================
   Display Results
   =================================================== */
function displayResults(data) {
    const isUp = data.direction === 'UP';

    // Summary cards
    document.getElementById('current-price').textContent   = `$${data.current_price}`;
    document.getElementById('predicted-price').textContent = `$${data.predicted_price}`;
    document.getElementById('direction').textContent       = isUp ? '📈 UP' : '📉 DOWN';
    document.getElementById('confidence').textContent      = `${data.confidence}%`;

    // Direction banner
    const banner = document.getElementById('direction-banner');
    banner.className = `card direction-card ${isUp ? 'direction-up' : 'direction-down'}`;

    document.getElementById('direction-icon').textContent  = isUp ? '📈' : '📉';
    document.getElementById('direction-title').textContent = isUp
        ? `${data.ticker} is predicted to go UP tomorrow`
        : `${data.ticker} is predicted to go DOWN tomorrow`;
    document.getElementById('direction-sub').textContent   =
        `Expected change: ${isUp ? '+' : '-'}${data.change_pct}% | Best model: ${data.best_model}`;
    document.getElementById('direction-badge').textContent = `${data.confidence}% confidence`;

    // Chart subtitle
    document.getElementById('chart-subtitle').textContent =
        `${data.ticker} — Last 90 days with Moving Averages`;

    // Model predictions grid
    const grid = document.getElementById('model-predictions');
    grid.innerHTML = '';
    for (const [modelName, price] of Object.entries(data.all_predictions)) {
        const isBest = modelName === data.best_model;
        const predUp = price > data.current_price;
        grid.innerHTML += `
            <div class="model-pred-card ${isBest ? 'best-model' : ''}">
                <div class="model-pred-name">${modelName}</div>
                <div class="model-pred-price">$${price}</div>
                <div style="color: ${predUp ? '#22c55e' : '#ef4444'}; font-size:0.82rem; margin-top:4px; font-weight:600;">
                    ${predUp ? '▲' : '▼'} ${Math.abs(((price - data.current_price) / data.current_price) * 100).toFixed(2)}%
                </div>
                ${isBest ? '<div class="best-badge">⭐ BEST MODEL</div>' : ''}
            </div>
        `;
    }

    // Render candlestick chart
    renderCandlestickChart(data.chart_data, data.ticker);

    // Show results
    document.getElementById('results-section').style.display = 'block';
    document.getElementById('results-section').scrollIntoView({ behavior: 'smooth' });
}

/* ===================================================
   Candlestick Chart (Plotly)
   =================================================== */
function renderCandlestickChart(chartData, ticker) {
    const candlestick = {
        type:        'candlestick',
        x:           chartData.dates,
        open:        chartData.open,
        high:        chartData.high,
        low:         chartData.low,
        close:       chartData.close,
        name:        ticker,
        increasing:  { line: { color: '#22c55e' }, fillcolor: 'rgba(34,197,94,0.7)' },
        decreasing:  { line: { color: '#ef4444' }, fillcolor: 'rgba(239,68,68,0.7)' },
    };

    const ma10Line = {
        type:  'scatter',
        mode:  'lines',
        x:     chartData.dates,
        y:     chartData.ma10,
        name:  'MA10',
        line:  { color: '#6366f1', width: 1.5, dash: 'dot' },
    };

    const ma50Line = {
        type:  'scatter',
        mode:  'lines',
        x:     chartData.dates,
        y:     chartData.ma50,
        name:  'MA50',
        line:  { color: '#f59e0b', width: 1.5, dash: 'dot' },
    };

    const volumeBar = {
        type:      'bar',
        x:         chartData.dates,
        y:         chartData.volume,
        name:      'Volume',
        yaxis:     'y2',
        marker:    { color: 'rgba(99,102,241,0.25)' },
        showlegend: true,
    };

    const layout = {
        paper_bgcolor: 'transparent',
        plot_bgcolor:  'transparent',
        font:          { family: 'Inter, sans-serif', color: '#8888aa', size: 11 },
        xaxis: {
            rangeslider:     { visible: false },
            gridcolor:       'rgba(42,42,69,0.8)',
            linecolor:       '#2a2a45',
            tickfont:        { color: '#8888aa', size: 10 },
            type:            'category',
            tickangle:       -30,
            nticks:          10,
        },
        yaxis: {
            gridcolor: 'rgba(42,42,69,0.8)',
            linecolor: '#2a2a45',
            tickfont:  { color: '#8888aa', size: 10 },
            tickprefix: '$',
            domain:    [0.25, 1],
        },
        yaxis2: {
            gridcolor: 'rgba(42,42,69,0.4)',
            linecolor: '#2a2a45',
            tickfont:  { color: '#8888aa', size: 9 },
            domain:    [0, 0.2],
            title:     { text: 'Volume', font: { size: 10 } },
        },
        legend: {
            orientation: 'h',
            x:           0,
            y:           1.08,
            font:        { size: 11, color: '#8888aa' },
            bgcolor:     'transparent',
        },
        margin:  { t: 40, r: 20, b: 60, l: 60 },
        hovermode: 'x unified',
        hoverlabel: {
            bgcolor:   '#16162a',
            bordercolor: '#6366f1',
            font:      { family: 'Inter', color: '#e8e8f0', size: 11 },
        },
    };

    const config = {
        responsive:    true,
        displaylogo:   false,
        modeBarButtonsToRemove: ['lasso2d', 'select2d', 'autoScale2d'],
    };

    Plotly.newPlot('candlestick-chart', [candlestick, ma10Line, ma50Line, volumeBar], layout, config);
}

/* ===================================================
   Send Email Report
   =================================================== */
async function sendReport() {
    const token  = localStorage.getItem('access_token');
    const btn    = document.getElementById('send-email-btn');
    const status = document.getElementById('email-status');

    if (!lastPredictionData || !lastTicker) {
        status.style.color = '#ef4444';
        status.textContent = 'No prediction data. Please predict first.';
        return;
    }

    btn.disabled = true;
    btn.textContent = '⏳ Sending...';

    try {
        const res = await fetch('/api/send-report', {
            method:  'POST',
            headers: {
                'Content-Type':  'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify({
                ticker: lastTicker,
                result: {
                    direction:       lastPredictionData.direction,
                    confidence:      lastPredictionData.confidence,
                    predicted_price: lastPredictionData.predicted_price,
                    current_price:   lastPredictionData.current_price,
                    best_model:      lastPredictionData.best_model,
                    change_pct:      lastPredictionData.change_pct,
                }
            })
        });

        const data = await res.json();

        if (res.ok) {
            status.style.color = '#22c55e';
            status.textContent = '✅ ' + data.message;
            btn.textContent = '📧 Report Sent!';
        } else {
            status.style.color = '#ef4444';
            status.textContent = '❌ ' + (data.error || 'Failed to send.');
            btn.disabled = false;
            btn.textContent = '📧 Send to My Email';
        }

    } catch (err) {
        status.style.color = '#ef4444';
        status.textContent = '❌ Network error. Try again.';
        btn.disabled = false;
        btn.textContent = '📧 Send to My Email';
    }
}

/* ===================================================
   Helpers
   =================================================== */
function showError(msg) {
    const card = document.getElementById('error-card');
    document.getElementById('error-msg').textContent = msg;
    card.style.display = 'block';
}

function hideError() {
    document.getElementById('error-card').style.display = 'none';
}

function hideResults() {
    document.getElementById('results-section').style.display = 'none';
}

// Enter key support
document.addEventListener('DOMContentLoaded', () => {
    const input = document.getElementById('ticker-input');
    if (input) {
        input.addEventListener('keydown', (e) => {
            if (e.key === 'Enter') handlePredict();
        });
    }
});
