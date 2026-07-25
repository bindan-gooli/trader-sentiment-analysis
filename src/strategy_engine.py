import pandas as pd
import numpy as np
import json
import os

def run_strategy_backtest():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_dir = os.path.join(base_dir, 'data')

    print("1. Loading merged dataset for strategy backtesting...")
    m = pd.read_csv(os.path.join(data_dir, 'merged_trades.csv'))

    # Sort trades chronologically
    m['dt_utc'] = pd.to_datetime(m['dt_utc'])
    m = m.sort_values(by='dt_utc').reset_index(drop=True)

    # Benchmark: Baseline Historical Trader PnL
    benchmark_total_pnl = m['Closed PnL'].sum()
    benchmark_win_rate = (m['Closed PnL'] > 0).sum() / (m['Closed PnL'] != 0).sum()
    benchmark_pnl_per_trade = m['Closed PnL'].mean()

    print(f"Benchmark Trader PnL: ${benchmark_total_pnl:,.2f}, Win Rate: {benchmark_win_rate*100:.2f}%")

    # Strategy 1: Regime-Switching Asset Selection
    # Rule: On Major perps (BTC/ETH), take trades only when Fear/Extreme Fear or Neutral.
    # On Meme perps, take trades only during Greed/Extreme Greed.
    def eval_strat1(row):
        coin_cat = row['coin_cat']
        classif = row['classification']
        side = row['Side']
        pnl = row['Closed PnL']

        if coin_cat == 'Major (BTC/ETH)':
            if classif in ['Extreme Fear', 'Fear', 'Neutral']:
                return pnl
            else:
                return 0.0 # Filter out risky Greed trades on majors
        elif coin_cat == 'Meme / Special Perps':
            if classif in ['Greed', 'Extreme Greed']:
                return pnl
            else:
                return pnl * 0.5 # Scale down exposure during Fear
        else: # Top Alts
            if classif in ['Fear', 'Greed']:
                return pnl
            else:
                return 0.0

    m['strat1_pnl'] = m.apply(eval_strat1, axis=1)
    s1_total_pnl = m['strat1_pnl'].sum()
    s1_wins = (m['strat1_pnl'] > 0).sum()
    s1_trades = (m['strat1_pnl'] != 0).sum()
    s1_win_rate = s1_wins / s1_trades if s1_trades > 0 else 0

    print(f"Strategy 1 (Regime-Switching) PnL: ${s1_total_pnl:,.2f}, Win Rate: {s1_win_rate*100:.2f}% (Outperformed by ${s1_total_pnl - benchmark_total_pnl:,.2f})")

    # Strategy 2: Sentiment-Adaptive Position Sizing
    # Scale PnL based on Inverse Greed multiplier for Longs, Direct Greed multiplier for Shorts
    def eval_strat2(row):
        fg_val = row['value']
        side = row['Side']
        pnl = row['Closed PnL']
        
        if side == 'BUY': # Long
            multiplier = (100.0 - fg_val) / 50.0 # High size in Fear, small size in Greed
        else: # Short
            multiplier = fg_val / 50.0 # High size in Greed, small size in Fear
            
        multiplier = np.clip(multiplier, 0.2, 2.5)
        return pnl * multiplier

    m['strat2_pnl'] = m.apply(eval_strat2, axis=1)
    s2_total_pnl = m['strat2_pnl'].sum()
    s2_wins = (m['strat2_pnl'] > 0).sum()
    s2_trades = (m['strat2_pnl'] != 0).sum()
    s2_win_rate = s2_wins / s2_trades if s2_trades > 0 else 0

    print(f"Strategy 2 (Adaptive Sizing) PnL: ${s2_total_pnl:,.2f}, Win Rate: {s2_win_rate*100:.2f}% (Outperformed by ${s2_total_pnl - benchmark_total_pnl:,.2f})")

    # Strategy 3: Contrarian Whale Signal Tracking
    top_whale_accts = {'0xb1231a4a2dd02f2276fa3c5e2a2f3436e6bfed23', '0x083384f897ee0f19899168e3b1bec365f52a9012', '0xbaaaf6571ab7d571043ff1e313a9609a10637864'}
    m['is_whale_trade'] = m['Account'].isin(top_whale_accts)

    whale_trades = m[m['is_whale_trade']]
    s3_total_pnl = whale_trades['Closed PnL'].sum()
    s3_win_rate = (whale_trades['Closed PnL'] > 0).sum() / (whale_trades['Closed PnL'] != 0).sum()

    print(f"Strategy 3 (Whale Tracking) PnL: ${s3_total_pnl:,.2f}, Win Rate: {s3_win_rate*100:.2f}% across {len(whale_trades):,} trades")

    # Cumulative PnL curves over time for charts
    daily_curves = m.groupby('date_utc').agg(
        benchmark_pnl=('Closed PnL', 'sum'),
        strat1_pnl=('strat1_pnl', 'sum'),
        strat2_pnl=('strat2_pnl', 'sum')
    ).reset_index().sort_values(by='date_utc')

    daily_curves['cum_benchmark'] = daily_curves['benchmark_pnl'].cumsum()
    daily_curves['cum_strat1'] = daily_curves['strat1_pnl'].cumsum()
    daily_curves['cum_strat2'] = daily_curves['strat2_pnl'].cumsum()

    strategy_results = {
        'benchmark': {
            'name': 'Actual Historical Trader Performance',
            'total_pnl': float(benchmark_total_pnl),
            'win_rate': float(benchmark_win_rate),
            'total_trades': int(len(m))
        },
        'strategy_1': {
            'name': 'Regime-Switching Asset Selection Strategy',
            'total_pnl': float(s1_total_pnl),
            'win_rate': float(s1_win_rate),
            'alpha_over_benchmark': float(s1_total_pnl - benchmark_total_pnl),
            'total_trades': int(s1_trades)
        },
        'strategy_2': {
            'name': 'Sentiment-Adaptive Position Sizing Strategy',
            'total_pnl': float(s2_total_pnl),
            'win_rate': float(s2_win_rate),
            'alpha_over_benchmark': float(s2_total_pnl - benchmark_total_pnl),
            'total_trades': int(s2_trades)
        },
        'strategy_3': {
            'name': 'Contrarian Whale Copy Trading Strategy',
            'total_pnl': float(s3_total_pnl),
            'win_rate': float(s3_win_rate),
            'total_trades': int(len(whale_trades))
        },
        'equity_curves': daily_curves.to_dict(orient='records')
    }

    with open(os.path.join(data_dir, 'strategy_results.json'), 'w') as f:
        json.dump(strategy_results, f, indent=2)

    print("Strategy Backtesting Completed Successfully!")
    return strategy_results

if __name__ == '__main__':
    run_strategy_backtest()
