import pandas as pd
import numpy as np
import scipy.stats as stats
import json
import os

def run_statistical_analysis():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_dir = os.path.join(base_dir, 'data')
    
    print("1. Loading processed data...")
    m = pd.read_csv(os.path.join(data_dir, 'merged_trades.csv'))
    daily = pd.read_csv(os.path.join(data_dir, 'daily_summary.csv'))
    acct = pd.read_csv(os.path.join(data_dir, 'account_summary.csv'))

    regimes = ['Extreme Fear', 'Fear', 'Neutral', 'Greed', 'Extreme Greed']
    results = {}

    # 1. ANOVA & Kruskal-Wallis for Trade PnL across Sentiment Regimes
    pnl_by_regime = [m[m['classification'] == r]['Closed PnL'].dropna() for r in regimes]
    f_stat, pnl_anova_p = stats.f_oneway(*pnl_by_regime)
    h_stat, pnl_kruskal_p = stats.kruskal(*pnl_by_regime)

    print(f"ANOVA F-stat: {f_stat:.4f}, p-value: {pnl_anova_p:.4e}")
    print(f"Kruskal-Wallis H-stat: {h_stat:.4f}, p-value: {pnl_kruskal_p:.4e}")

    results['anova_pnl'] = {
        'f_statistic': float(f_stat),
        'p_value': float(pnl_anova_p),
        'significant': bool(pnl_anova_p < 0.05)
    }
    results['kruskal_pnl'] = {
        'h_statistic': float(h_stat),
        'p_value': float(pnl_kruskal_p),
        'significant': bool(pnl_kruskal_p < 0.05)
    }

    # 2. Chi-Square Test for Win Rate across Sentiment Regimes
    win_contingency = pd.crosstab(m['classification'], m['pnl_type']).reindex(regimes)
    chi2_win, p_win, dof_win, ex_win = stats.chi2_contingency(win_contingency)
    print(f"Chi2 Win Rate: {chi2_win:.4f}, p-value: {p_win:.4e}")

    results['chi2_win_rate'] = {
        'chi2_stat': float(chi2_win),
        'p_value': float(p_win),
        'significant': bool(p_win < 0.05)
    }

    # 3. Chi-Square Test for Direction (Side) across Sentiment Regimes
    side_contingency = pd.crosstab(m['classification'], m['Side']).reindex(regimes)
    chi2_side, p_side, dof_side, ex_side = stats.chi2_contingency(side_contingency)
    print(f"Chi2 Order Side: {chi2_side:.4f}, p-value: {p_side:.4e}")

    results['chi2_side'] = {
        'chi2_stat': float(chi2_side),
        'p_value': float(p_side),
        'significant': bool(p_side < 0.05)
    }

    # 4. Correlation Analysis (Daily F&G score vs Metrics)
    metrics = ['total_pnl', 'mean_pnl', 'win_rate', 'total_volume', 'avg_size', 'long_short_ratio']
    corr_results = {}

    for metric in metrics:
        valid_df = daily[['value', metric]].dropna()
        p_corr, p_val = stats.pearsonr(valid_df['value'], valid_df[metric])
        s_corr, s_val = stats.spearmanr(valid_df['value'], valid_df[metric])
        corr_results[metric] = {
            'pearson_r': float(p_corr),
            'pearson_p': float(p_val),
            'spearman_rho': float(s_corr),
            'spearman_p': float(s_val)
        }
        print(f"Correlation F&G vs {metric}: Pearson r={p_corr:.4f} (p={p_val:.4f}), Spearman rho={s_corr:.4f} (p={s_val:.4f})")

    results['correlations'] = corr_results

    # 5. Asset Category Specific Performance Breakdown
    coin_cat_summary = m.groupby(['coin_cat', 'classification']).agg(
        trades=('Trade ID', 'count'),
        total_pnl=('Closed PnL', 'sum'),
        mean_pnl=('Closed PnL', 'mean'),
        median_pnl=('Closed PnL', 'median'),
        win_rate=('is_win', lambda x: float((x.sum() / (m.loc[x.index, 'Closed PnL'] != 0).sum())) if (m.loc[x.index, 'Closed PnL'] != 0).sum() > 0 else 0.0),
        total_vol=('Size USD', 'sum'),
        avg_size=('Size USD', 'mean')
    ).reset_index()

    results['coin_category_breakdown'] = coin_cat_summary.to_dict(orient='records')

    # 6. Overall Sentiment Summary Stats
    sentiment_overall = m.groupby('classification').agg(
        trades=('Trade ID', 'count'),
        total_pnl=('Closed PnL', 'sum'),
        mean_pnl=('Closed PnL', 'mean'),
        median_pnl=('Closed PnL', 'median'),
        std_pnl=('Closed PnL', 'std'),
        win_rate=('is_win', lambda x: float((x.sum() / (m.loc[x.index, 'Closed PnL'] != 0).sum())) if (m.loc[x.index, 'Closed PnL'] != 0).sum() > 0 else 0.0),
        total_volume=('Size USD', 'sum'),
        avg_trade_size=('Size USD', 'mean'),
        buy_ratio=('Side', lambda x: float((x == 'BUY').mean()))
    ).reindex(regimes).reset_index()

    results['sentiment_regime_summary'] = sentiment_overall.to_dict(orient='records')

    # Save to JSON
    with open(os.path.join(data_dir, 'statistical_results.json'), 'w') as f:
        json.dump(results, f, indent=2)

    print("Statistical Analysis Completed Successfully!")
    return results

if __name__ == '__main__':
    run_statistical_analysis()
