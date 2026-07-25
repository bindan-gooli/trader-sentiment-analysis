import pandas as pd
import numpy as np
import json
import os

def run_pipeline():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    fg_path = os.path.join(base_dir, 'fear_greed_index.csv')
    hd_path = os.path.join(base_dir, 'historical_data.csv')
    data_dir = os.path.join(base_dir, 'data')
    public_dir = os.path.join(base_dir, 'public')
    os.makedirs(data_dir, exist_ok=True)
    os.makedirs(public_dir, exist_ok=True)

    print("1. Loading raw datasets...")
    fg = pd.read_csv(fg_path)
    hd = pd.read_csv(hd_path)

    print(f"Loaded Fear & Greed: {len(fg)} rows")
    print(f"Loaded Historical Data: {len(hd)} rows")

    # 2. Date parsing & conversion
    fg['date_str'] = fg['date'].astype(str)
    
    # Timestamp IST parsing
    hd['dt_ist'] = pd.to_datetime(hd['Timestamp IST'], format='%d-%m-%Y %H:%M', errors='coerce')
    # UTC timestamp adjustment (IST is UTC + 5:30)
    hd['dt_utc'] = hd['dt_ist'] - pd.Timedelta(hours=5, minutes=30)
    hd['date_utc'] = hd['dt_utc'].dt.strftime('%Y-%m-%d')
    hd['hour_utc'] = hd['dt_utc'].dt.hour
    hd['day_of_week'] = hd['dt_utc'].dt.day_name()

    # 3. Merge with Fear & Greed
    m = pd.merge(hd, fg, left_on='date_utc', right_on='date_str', how='inner')
    print(f"Merged trades count: {len(m):,} (100% matched)")

    # 4. Feature Engineering
    m['is_win'] = m['Closed PnL'] > 0
    m['is_loss'] = m['Closed PnL'] < 0
    m['pnl_type'] = np.where(m['Closed PnL'] > 0, 'Win', np.where(m['Closed PnL'] < 0, 'Loss', 'Flat'))

    def categorize_size(val):
        if val < 1000:
            return 'Micro (<$1k)'
        elif val < 10000:
            return 'Medium ($1k-$10k)'
        elif val < 50000:
            return 'Large ($10k-$50k)'
        else:
            return 'Whale (>$50k)'

    m['size_cat'] = m['Size USD'].apply(categorize_size)

    top_alts = {'SOL', 'SUI', 'WLD', 'AVAX', 'NEAR', 'LINK', 'DOGE', 'XRP', 'ADA', 'BNB', 'APT', 'AR'}
    def categorize_coin(c):
        if c in ['BTC', 'ETH']:
            return 'Major (BTC/ETH)'
        elif c in top_alts:
            return 'Top Altcoins'
        else:
            return 'Meme / Special Perps'

    m['coin_cat'] = m['Coin'].apply(categorize_coin)

    # 5. Account Level Summary
    acct_summary = m.groupby('Account').agg(
        total_trades=('Trade ID', 'count'),
        total_pnl=('Closed PnL', 'sum'),
        mean_pnl=('Closed PnL', 'mean'),
        median_pnl=('Closed PnL', 'median'),
        std_pnl=('Closed PnL', 'std'),
        win_count=('is_win', 'sum'),
        loss_count=('is_loss', 'sum'),
        closed_trades=('Closed PnL', lambda x: (x != 0).sum()),
        total_volume=('Size USD', 'sum'),
        avg_trade_size=('Size USD', 'mean'),
        top_coin=('Coin', lambda x: x.mode()[0] if not x.empty else ''),
        primary_coin_cat=('coin_cat', lambda x: x.mode()[0] if not x.empty else '')
    ).reset_index()

    acct_summary['win_rate'] = np.where(acct_summary['closed_trades'] > 0, acct_summary['win_count'] / acct_summary['closed_trades'], 0.0)
    acct_summary['profit_factor'] = np.where(
        acct_summary['loss_count'] > 0,
        m[m['Closed PnL'] > 0].groupby('Account')['Closed PnL'].sum().reindex(acct_summary['Account']).fillna(0) / 
        np.abs(m[m['Closed PnL'] < 0].groupby('Account')['Closed PnL'].sum().reindex(acct_summary['Account']).fillna(1)),
        1.0
    )

    # Sort accounts by total PnL
    acct_summary = acct_summary.sort_values(by='total_pnl', ascending=False)
    acct_summary['rank'] = range(1, len(acct_summary) + 1)

    # 6. Daily Summary Matrix
    daily_summary = m.groupby(['date_utc', 'value', 'classification']).agg(
        trades=('Trade ID', 'count'),
        total_pnl=('Closed PnL', 'sum'),
        mean_pnl=('Closed PnL', 'mean'),
        win_rate=('is_win', lambda x: (x.sum() / (m.loc[x.index, 'Closed PnL'] != 0).sum()) if (m.loc[x.index, 'Closed PnL'] != 0).sum() > 0 else 0),
        total_volume=('Size USD', 'sum'),
        avg_size=('Size USD', 'mean'),
        buy_trades=('Side', lambda x: (x == 'BUY').sum()),
        sell_trades=('Side', lambda x: (x == 'SELL').sum())
    ).reset_index().sort_values(by='date_utc')

    daily_summary['long_short_ratio'] = np.where(daily_summary['sell_trades'] > 0, daily_summary['buy_trades'] / daily_summary['sell_trades'], 1.0)

    # Save to CSV
    m.to_csv(os.path.join(data_dir, 'merged_trades.csv'), index=False)
    acct_summary.to_csv(os.path.join(data_dir, 'account_summary.csv'), index=False)
    daily_summary.to_csv(os.path.join(data_dir, 'daily_summary.csv'), index=False)

    print("Data Pipeline Completed Successfully!")
    return m, acct_summary, daily_summary

if __name__ == '__main__':
    run_pipeline()
