import pandas as pd
import json
import os

def export_json():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_dir = os.path.join(base_dir, 'data')
    public_dir = os.path.join(base_dir, 'public')

    print("Consolidating dashboard JSON data...")
    with open(os.path.join(data_dir, 'statistical_results.json')) as f:
        stats_res = json.load(f)

    with open(os.path.join(data_dir, 'account_clusters.json')) as f:
        acct_clusters = json.load(f)

    with open(os.path.join(data_dir, 'strategy_results.json')) as f:
        strat_res = json.load(f)

    daily_df = pd.read_csv(os.path.join(data_dir, 'daily_summary.csv'))
    
    # Downsample daily trends or aggregate by month for clean charts if needed
    daily_trends = daily_df[['date_utc', 'value', 'classification', 'total_pnl', 'win_rate', 'total_volume', 'avg_size', 'long_short_ratio']].to_dict(orient='records')

    # Top traded coins summary
    m = pd.read_csv(os.path.join(data_dir, 'merged_trades.csv'))
    coin_summary = m.groupby('Coin').agg(
        trades=('Trade ID', 'count'),
        total_pnl=('Closed PnL', 'sum'),
        mean_pnl=('Closed PnL', 'mean'),
        win_rate=('is_win', lambda x: float((x.sum() / (m.loc[x.index, 'Closed PnL'] != 0).sum())) if (m.loc[x.index, 'Closed PnL'] != 0).sum() > 0 else 0.0),
        total_vol=('Size USD', 'sum')
    ).reset_index().sort_values(by='trades', ascending=False).head(20).to_dict(orient='records')

    dashboard_data = {
        'overview': {
            'total_trades': int(len(m)),
            'total_pnl': float(m['Closed PnL'].sum()),
            'unique_accounts': int(m['Account'].nunique()),
            'unique_coins': int(m['Coin'].nunique()),
            'overall_win_rate': float((m['Closed PnL'] > 0).sum() / (m['Closed PnL'] != 0).sum()),
            'total_volume': float(m['Size USD'].sum()),
            'date_start': str(m['date_utc'].min()),
            'date_end': str(m['date_utc'].max())
        },
        'sentiment_regimes': stats_res['sentiment_regime_summary'],
        'statistical_tests': {
            'anova': stats_res['anova_pnl'],
            'kruskal': stats_res['kruskal_pnl'],
            'chi2_win': stats_res['chi2_win_rate'],
            'chi2_side': stats_res['chi2_side'],
            'correlations': stats_res['correlations']
        },
        'coin_category_breakdown': stats_res['coin_category_breakdown'],
        'top_coins': coin_summary,
        'accounts': acct_clusters,
        'strategies': strat_res,
        'daily_trends': daily_trends
    }

    with open(os.path.join(public_dir, 'dashboard_data.json'), 'w') as f:
        json.dump(dashboard_data, f, indent=2)

    # Also save to root directory for easy access
    with open(os.path.join(base_dir, 'dashboard_data.json'), 'w') as f:
        json.dump(dashboard_data, f, indent=2)

    print("Dashboard JSON Exported Successfully!")

if __name__ == '__main__':
    export_json()
