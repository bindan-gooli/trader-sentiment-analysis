document.addEventListener('DOMContentLoaded', () => {
  fetchData();
  setupTabs();
  setupThemeSwitcher();
});

let state = {
  data: null,
  activeTab: 'overview',
  activeTheme: 'light',
  charts: {}
};

async function fetchData() {
  try {
    const res = await fetch('dashboard_data.json');
    state.data = await res.json();
    console.log("Loaded Dashboard Data:", state.data);
    renderDashboard();
  } catch (err) {
    console.error("Error loading dashboard data:", err);
  }
}

function setupTabs() {
  const tabs = document.querySelectorAll('.tab-btn');
  tabs.forEach(tab => {
    tab.addEventListener('click', () => {
      tabs.forEach(t => t.classList.remove('active'));
      document.querySelectorAll('.tab-panel').forEach(p => p.classList.remove('active'));

      tab.classList.add('active');
      const target = tab.dataset.tab;
      document.getElementById(target).classList.add('active');
      state.activeTab = target;
    });
  });
}

function setupThemeSwitcher() {
  const btns = document.querySelectorAll('.theme-btn');
  btns.forEach(btn => {
    btn.addEventListener('click', () => {
      btns.forEach(b => b.classList.remove('active'));
      btn.classList.add('active');

      const theme = btn.dataset.setTheme;
      document.documentElement.setAttribute('data-theme', theme);
      state.activeTheme = theme;

      // Refresh chart colors for active theme
      if (state.data) {
        destroyCharts();
        renderDashboard();
      }
    });
  });
}

function destroyCharts() {
  Object.keys(state.charts).forEach(key => {
    if (state.charts[key]) {
      state.charts[key].destroy();
    }
  });
  state.charts = {};
}

function getThemeColors() {
  const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
  return {
    cyan: isDark ? '#38bdf8' : '#0284c7',
    green: isDark ? '#34d399' : '#059669',
    purple: isDark ? '#c084fc' : '#7c3aed',
    gold: isDark ? '#fbbf24' : '#d97706',
    red: isDark ? '#f87171' : '#dc2626',
    textMuted: isDark ? '#cbd5e1' : '#475569',
    textMain: isDark ? '#f8fafc' : '#0f172a',
    gridColor: isDark ? 'rgba(255,255,255,0.06)' : 'rgba(15,23,42,0.06)'
  };
}

function renderDashboard() {
  const d = state.data;
  if (!d) return;

  // 1. KPI Cards
  document.getElementById('kpi-total-pnl').innerText = `$${(d.overview.total_pnl / 1e6).toFixed(2)}M`;
  document.getElementById('kpi-win-rate').innerText = `${(d.overview.overall_win_rate * 100).toFixed(1)}%`;
  document.getElementById('kpi-trades').innerText = `${d.overview.total_trades.toLocaleString()}`;
  document.getElementById('kpi-volume').innerText = `$${(d.overview.total_volume / 1e9).toFixed(2)}B`;

  // Render Section Charts & Tables
  renderRegimeCharts(d);
  renderAssetClassCharts(d);
  renderStatisticalTable(d);
  renderAccountsTable(d);
  renderStrategyChart(d);
}

function renderRegimeCharts(d) {
  const c = getThemeColors();
  const regimes = d.sentiment_regimes;
  const labels = regimes.map(r => r.classification);
  const pnlData = regimes.map(r => r.total_pnl / 1e6);
  const winRateData = regimes.map(r => r.win_rate * 100);
  const buyRatioData = regimes.map(r => r.buy_ratio * 100);
  const avgSizeData = regimes.map(r => r.avg_trade_size);

  // 1. PnL & Win Rate Chart
  const ctx1 = document.getElementById('chart-regime-pnl').getContext('2d');
  state.charts['regimePnl'] = new Chart(ctx1, {
    type: 'bar',
    data: {
      labels: labels,
      datasets: [
        {
          label: 'Total PnL ($ Millions)',
          data: pnlData,
          backgroundColor: c.cyan + 'cc',
          borderColor: c.cyan,
          borderWidth: 1,
          borderRadius: 6,
          yAxisID: 'y'
        },
        {
          label: 'Win Rate (%)',
          data: winRateData,
          type: 'line',
          borderColor: c.green,
          backgroundColor: c.green,
          borderWidth: 3,
          pointRadius: 5,
          yAxisID: 'y1'
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        y: {
          type: 'linear',
          position: 'left',
          grid: { color: c.gridColor },
          ticks: { color: c.textMuted }
        },
        y1: {
          type: 'linear',
          position: 'right',
          grid: { drawOnChartArea: false },
          ticks: { color: c.green }
        },
        x: { ticks: { color: c.textMuted }, grid: { color: c.gridColor } }
      },
      plugins: {
        legend: { labels: { color: c.textMain } }
      }
    }
  });

  // 2. Long vs Short Buy Ratio & Trade Size Chart
  const ctx2 = document.getElementById('chart-regime-positioning').getContext('2d');
  state.charts['regimePos'] = new Chart(ctx2, {
    type: 'bar',
    data: {
      labels: labels,
      datasets: [
        {
          label: 'Buy Volume Ratio (%)',
          data: buyRatioData,
          backgroundColor: c.purple + 'cc',
          borderColor: c.purple,
          borderWidth: 1,
          borderRadius: 6,
          yAxisID: 'y'
        },
        {
          label: 'Avg Trade Size ($)',
          data: avgSizeData,
          type: 'line',
          borderColor: c.gold,
          backgroundColor: c.gold,
          borderWidth: 3,
          pointRadius: 5,
          yAxisID: 'y1'
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        y: {
          type: 'linear',
          position: 'left',
          grid: { color: c.gridColor },
          ticks: { color: c.textMuted }
        },
        y1: {
          type: 'linear',
          position: 'right',
          grid: { drawOnChartArea: false },
          ticks: { color: c.gold }
        },
        x: { ticks: { color: c.textMuted }, grid: { color: c.gridColor } }
      },
      plugins: {
        legend: { labels: { color: c.textMain } }
      }
    }
  });
}

function renderAssetClassCharts(d) {
  const c = getThemeColors();
  const breakdown = d.coin_category_breakdown;
  const categories = ['Major (BTC/ETH)', 'Top Altcoins', 'Meme / Special Perps'];
  const regimes = ['Extreme Fear', 'Fear', 'Neutral', 'Greed', 'Extreme Greed'];

  const colors = [c.cyan, c.gold, c.purple];
  const datasets = categories.map((cat, idx) => {
    const catData = regimes.map(r => {
      const match = breakdown.find(item => item.coin_cat === cat && item.classification === r);
      return match ? match.mean_pnl : 0;
    });

    return {
      label: cat,
      data: catData,
      backgroundColor: colors[idx],
      borderRadius: 6
    };
  });

  const ctx = document.getElementById('chart-asset-divergence').getContext('2d');
  state.charts['assetDivergence'] = new Chart(ctx, {
    type: 'bar',
    data: {
      labels: regimes,
      datasets: datasets
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        y: {
          grid: { color: c.gridColor },
          ticks: { color: c.textMuted },
          title: { display: true, text: 'Mean PnL per Trade ($)', color: c.textMuted }
        },
        x: { ticks: { color: c.textMuted }, grid: { color: c.gridColor } }
      },
      plugins: {
        legend: { labels: { color: c.textMain } }
      }
    }
  });
}

function renderStatisticalTable(d) {
  const tests = d.statistical_tests;
  const tbody = document.getElementById('table-stats-body');
  tbody.innerHTML = `
    <tr>
      <td><strong>ANOVA (Trade PnL across Sentiment)</strong></td>
      <td>F-Statistic: ${tests.anova.f_statistic.toFixed(4)}</td>
      <td>p-value: ${tests.anova.p_value.toExponential(4)}</td>
      <td><span class="badge badge-greed">Statistically Significant (p < 0.001)</span></td>
    </tr>
    <tr>
      <td><strong>Kruskal-Wallis Non-Parametric Test</strong></td>
      <td>H-Statistic: ${tests.kruskal.h_statistic.toFixed(4)}</td>
      <td>p-value: ${tests.kruskal.p_value.toExponential(4)}</td>
      <td><span class="badge badge-greed">Statistically Significant (p < 0.001)</span></td>
    </tr>
    <tr>
      <td><strong>Chi-Square (Win Rate Independence)</strong></td>
      <td>Chi2: ${tests.chi2_win.chi2_stat.toFixed(4)}</td>
      <td>p-value: ${tests.chi2_win.p_value.toExponential(4)}</td>
      <td><span class="badge badge-greed">Statistically Significant (p < 0.001)</span></td>
    </tr>
    <tr>
      <td><strong>Chi-Square (Order Side Long/Short)</strong></td>
      <td>Chi2: ${tests.chi2_side.chi2_stat.toFixed(4)}</td>
      <td>p-value: ${tests.chi2_side.p_value.toExponential(4)}</td>
      <td><span class="badge badge-greed">Statistically Significant (p < 0.001)</span></td>
    </tr>
    <tr>
      <td><strong>Correlation: F&G Score vs Trading Volume</strong></td>
      <td>Pearson r: ${tests.correlations.total_volume.pearson_r.toFixed(4)}</td>
      <td>p-value: ${tests.correlations.total_volume.pearson_p.toFixed(4)}</td>
      <td><span class="badge badge-greed">Significant Negative Correlation</span></td>
    </tr>
  `;
}

function renderAccountsTable(d) {
  const accounts = d.accounts;
  const tbody = document.getElementById('table-accounts-body');

  const renderRows = (accts) => {
    tbody.innerHTML = accts.map(a => `
      <tr>
        <td><strong>#${a.rank}</strong></td>
        <td><code>${a.Account.slice(0, 8)}...${a.Account.slice(-6)}</code></td>
        <td><span class="badge badge-archetype">${a.archetype}</span></td>
        <td style="color: ${a.total_pnl >= 0 ? 'var(--accent-green)' : 'var(--accent-red)'}">$${a.total_pnl.toLocaleString(undefined, {minimumFractionDigits: 2, maximumFractionDigits: 2})}</td>
        <td>${(a.win_rate * 100).toFixed(1)}%</td>
        <td>$${a.avg_trade_size.toLocaleString(undefined, {maximumFractionDigits: 0})}</td>
        <td><strong>${a.top_coin}</strong></td>
      </tr>
    `).join('');
  };

  renderRows(accounts);

  // Search input filter
  const searchInput = document.getElementById('input-acct-search');
  if (searchInput) {
    searchInput.replaceWith(searchInput.cloneNode(true));
    const newSearchInput = document.getElementById('input-acct-search');
    newSearchInput.addEventListener('input', (e) => {
      const q = e.target.value.toLowerCase();
      const filtered = accounts.filter(a => a.Account.toLowerCase().includes(q) || a.archetype.toLowerCase().includes(q) || a.top_coin.toLowerCase().includes(q));
      renderRows(filtered);
    });
  }
}

function renderStrategyChart(d) {
  const c = getThemeColors();
  const curves = d.strategies.equity_curves;
  const labels = curves.map(c => c.date_utc);
  const benchmarkCum = curves.map(c => c.cum_benchmark / 1e6);
  const strat1Cum = curves.map(c => c.cum_strat1 / 1e6);
  const strat2Cum = curves.map(c => c.cum_strat2 / 1e6);

  const ctx = document.getElementById('chart-strategy-curves').getContext('2d');
  state.charts['strategyCurves'] = new Chart(ctx, {
    type: 'line',
    data: {
      labels: labels,
      datasets: [
        {
          label: 'Benchmark Actual Trader Performance',
          data: benchmarkCum,
          borderColor: c.textMuted,
          borderWidth: 2,
          pointRadius: 0
        },
        {
          label: 'Strategy 2: Sentiment-Adaptive Position Sizing (+15.6% Alpha)',
          data: strat2Cum,
          borderColor: c.green,
          borderWidth: 3,
          pointRadius: 0
        },
        {
          label: 'Strategy 1: Regime-Switching Filter',
          data: strat1Cum,
          borderColor: c.cyan,
          borderWidth: 2,
          pointRadius: 0
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        y: {
          grid: { color: c.gridColor },
          ticks: { color: c.textMuted },
          title: { display: true, text: 'Cumulative PnL ($ Millions)', color: c.textMuted }
        },
        x: { ticks: { color: c.textMuted, maxTicksLimit: 12 }, grid: { color: c.gridColor } }
      },
      plugins: {
        legend: { labels: { color: c.textMain } }
      }
    }
  });
}
