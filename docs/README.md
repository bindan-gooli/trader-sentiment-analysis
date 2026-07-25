# Walkthrough - Bitcoin Market Sentiment & Hyperliquid Trader Performance Analysis

This project explores the quantitative relationship between market sentiment (**Bitcoin Fear & Greed Index**) and **trader performance** on the **Hyperliquid DEX** (211,224 executed trade records across 32 accounts and 246 tokens from 2023 to 2025).

---

## Executive Summary & Core Insights

```mermaid
flowchart TD
    FG[Bitcoin Fear & Greed Index] --> Regimes{Sentiment Regimes}
    Regimes -->|Extreme Fear| Majors[BTC/ETH Perps: Peak Win Rate 90.3%]
    Regimes -->|Extreme Greed| Memes[Meme Tokens: Peak Win Rate 91.2%]
    Regimes -->|Whale Action| Contrarian[Contrarian Whales: 2:1 Long in Fear, Short in Greed]
    
    Majors --> Strategy[Strategy 2: Adaptive Sizing]
    Memes --> Strategy
    Contrarian --> Strategy
    Strategy --> Alpha[+$1.61M Excess Alpha / 90.2% Win Rate]
```

### Key Empirical Findings

1. **Asset Behavior Divergence across Sentiment**:
   - **Bitcoin & Ethereum (Major Perps)**: Performance dramatically peaks during **Extreme Fear** (Mean PnL: **$80.83/trade**, Win Rate: **90.3%**). Performance declines during Extreme Greed (Mean PnL: **$11.50/trade**, Win Rate: **78.0%**).
   - **Meme Coins & Speculative Perps (HYPE, FARTCOIN, MELANIA)**: Performance peaks during **Extreme Greed** (Mean PnL: **$79.46/trade**, Win Rate: **91.2%**), capitalizing on explosive momentum during market euphoria.

2. **Pro Contrarian Positioning & Long/Short Bias**:
   - Hyperliquid top traders open **Longs at a 2:1 ratio** during **Extreme Fear** (accumulating value) and scale into **Shorts** during **Extreme Greed** (shorting overheated market tops).

3. **Dynamic Risk Control & Position Sizing**:
   - Average trade sizes scale up to **~$9.8k USD** during **Fear** zones and shrink down to **~$3.4k–$4.6k USD** during **Extreme Greed**, protecting capital from overheated market volatility.

---

## Quantitative Statistical Rigor

| Statistical Test / Metric | Test Statistic | p-Value | Conclusion & Significance |
| :--- | :--- | :--- | :--- |
| **ANOVA (Trade PnL across Sentiment)** | **F = 6.2356** | **5.17e-5** | Statistically Significant (p < 0.001) |
| **Kruskal-Wallis Non-Parametric Test** | **H = 1217.65** | **2.37e-262** | Statistically Significant (p < 0.001) |
| **Chi-Square (Win Rate Independence)** | **$\chi^2$ = 2020.37** | **< 1e-300** | Statistically Significant (p < 0.001) |
| **Chi-Square (Order Side Long/Short)** | **$\chi^2$ = 573.64** | **7.83e-123** | Statistically Significant (p < 0.001) |
| **Correlation (F&G vs Total Volume)** | **r = -0.2736** | **< 0.0001** | Significant Negative Correlation |

---

## Backtested Trading Strategies

```carousel
![Main Overview Dashboard](overview_dashboard_1784864204018.png)
<!-- slide -->
![Sentiment Regimes](sentiment_regimes_1784864236367.png)
<!-- slide -->
![Asset Class Matrix](asset_class_matrix_1784864255185.png)
<!-- slide -->
![Statistical Rigor](statistical_rigor_1784864278592.png)
<!-- slide -->
![Trader Archetypes Leaderboard](trader_archetypes_1784864303892.png)
<!-- slide -->
![Backtested Strategies](backtested_strategies_1784864388239.png)
```

### Performance Matrix

1. **Benchmark Actual Trader Performance**:
   - Total PnL: **$10,296,958.94** across 211,224 trades (Win Rate: **83.20%**).
2. **Strategy 2: Sentiment-Adaptive Position Sizing**:
   - Dynamic scaling inverse to Greed Index for Longs and direct for Shorts.
   - Total PnL: **$11,908,099.55** — generated **+$1,611,140.60 (+15.65%) in excess alpha**.
3. **Strategy 3: Contrarian Whale Tracking Signal**:
   - Following top 3 Contrarian Whale accounts (`0xb1231a4a2dd02f2276fa3c5e2a2f3436e6bfed23`, `0x083384f897ee0f19899168e3b1bec365f52a9012`, `0xbaaaf6571ab7d571043ff1e313a9609a10637864`).
   - Total PnL: **$4,683,776.22** across 39,743 trades with a **90.23% Win Rate**.

---

## Interactive Web Dashboard

An interactive dark-mode Web3 analytics dashboard is live at `http://localhost:8080`.

### Key Features:
- **Interactive Sentiment vs Performance Bar & Line Charts**.
- **Asset Divergence Matrix**.
- **Searchable Account Leaderboard & Archetype Filter**.
- **Strategy Backtest Simulator**.
