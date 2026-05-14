/* ===================================================
   StockPredict AI — Performance Page Scripts
   =================================================== */

document.addEventListener('DOMContentLoaded', function () {
    initPerformancePage();
});

function initPerformancePage() {
    const rows = document.querySelectorAll('#perf-tbody tr');
    if (!rows.length) return;

    const models = [];
    const maes   = [];
    const rmses  = [];
    const r2s    = [];

    let bestR2    = -Infinity;
    let bestModel = '';
    let bestR2Val = 0;

    rows.forEach(row => {
        const cells  = row.querySelectorAll('td');
        const model  = cells[0].textContent.trim();
        const mae    = parseFloat(cells[1].textContent.replace('$', ''));
        const rmse   = parseFloat(cells[2].textContent.replace('$', ''));
        const r2     = parseFloat(cells[3].textContent);

        models.push(model);
        maes.push(mae);
        rmses.push(rmse);
        r2s.push(r2);

        if (r2 > bestR2) {
            bestR2    = r2;
            bestModel = model;
            bestR2Val = r2;
        }
    });

    // Best model banner
    document.getElementById('best-model-name').textContent = '🏆 ' + bestModel;
    document.getElementById('best-model-r2').textContent   = 'R² = ' + bestR2Val.toFixed(4);

    // Render charts
    renderR2Chart(models, r2s);
    renderMAEChart(models, maes);
    renderRMSEChart(models, rmses);
}

/* ===================================================
   Chart Config Helper
   =================================================== */
function getBaseLayout(title) {
    return {
        paper_bgcolor: 'transparent',
        plot_bgcolor:  'transparent',
        font:          { family: 'Inter, sans-serif', color: '#8888aa', size: 11 },
        title: {
            text:      title,
            font:      { color: '#e8e8f0', size: 13, family: 'Inter' },
            x:         0.02,
        },
        xaxis: {
            gridcolor:  'rgba(42,42,69,0.6)',
            linecolor:  '#2a2a45',
            tickfont:   { color: '#8888aa', size: 10 },
            tickangle:  0,
        },
        yaxis: {
            gridcolor:  'rgba(42,42,69,0.6)',
            linecolor:  '#2a2a45',
            tickfont:   { color: '#8888aa', size: 10 },
        },
        margin:    { t: 50, r: 20, b: 50, l: 60 },
        showlegend: false,
        bargap:    0.35,
    };
}

const plotConfig = {
    responsive:  true,
    displaylogo: false,
    modeBarButtonsToRemove: ['lasso2d', 'select2d', 'zoom2d', 'pan2d', 'autoScale2d'],
};

/* ===================================================
   R² Chart
   =================================================== */
function renderR2Chart(models, r2s) {
    const colors = models.map((_, i) =>
        i === r2s.indexOf(Math.max(...r2s))
            ? '#6366f1'
            : 'rgba(99,102,241,0.35)'
    );

    const trace = {
        type:        'bar',
        x:           models,
        y:           r2s,
        marker:      {
            color:        colors,
            line:         { color: '#6366f1', width: 1 },
            borderradius: 6,
        },
        text:        r2s.map(v => v.toFixed(4)),
        textposition: 'outside',
        textfont:    { color: '#e8e8f0', size: 11 },
        hovertemplate: '<b>%{x}</b><br>R² Score: %{y:.4f}<extra></extra>',
    };

    const layout = {
        ...getBaseLayout('R² Score (Higher is Better)'),
        yaxis: {
            ...getBaseLayout('').yaxis,
            range: [0, Math.max(...r2s) * 1.15],
        },
    };

    Plotly.newPlot('r2-chart', [trace], layout, plotConfig);
}

/* ===================================================
   MAE Chart
   =================================================== */
function renderMAEChart(models, maes) {
    const colors = models.map((_, i) =>
        i === maes.indexOf(Math.min(...maes))
            ? '#22c55e'
            : 'rgba(34,197,94,0.35)'
    );

    const trace = {
        type:         'bar',
        x:            models,
        y:            maes,
        marker:       {
            color:        colors,
            line:         { color: '#22c55e', width: 1 },
        },
        text:         maes.map(v => '$' + v.toFixed(2)),
        textposition: 'outside',
        textfont:     { color: '#e8e8f0', size: 11 },
        hovertemplate: '<b>%{x}</b><br>MAE: $%{y:.2f}<extra></extra>',
    };

    const layout = {
        ...getBaseLayout('MAE — Mean Absolute Error (Lower is Better)'),
        yaxis: {
            ...getBaseLayout('').yaxis,
            tickprefix: '$',
            range:      [0, Math.max(...maes) * 1.2],
        },
    };

    Plotly.newPlot('mae-chart', [trace], layout, plotConfig);
}

/* ===================================================
   RMSE Chart
   =================================================== */
function renderRMSEChart(models, rmses) {
    const colors = models.map((_, i) =>
        i === rmses.indexOf(Math.min(...rmses))
            ? '#f59e0b'
            : 'rgba(245,158,11,0.35)'
    );

    const trace = {
        type:         'bar',
        x:            models,
        y:            rmses,
        marker:       {
            color:        colors,
            line:         { color: '#f59e0b', width: 1 },
        },
        text:         rmses.map(v => '$' + v.toFixed(2)),
        textposition: 'outside',
        textfont:     { color: '#e8e8f0', size: 11 },
        hovertemplate: '<b>%{x}</b><br>RMSE: $%{y:.2f}<extra></extra>',
    };

    const layout = {
        ...getBaseLayout('RMSE — Root Mean Square Error (Lower is Better)'),
        yaxis: {
            ...getBaseLayout('').yaxis,
            tickprefix: '$',
            range:      [0, Math.max(...rmses) * 1.2],
        },
    };

    Plotly.newPlot('rmse-chart', [trace], layout, plotConfig);
}
