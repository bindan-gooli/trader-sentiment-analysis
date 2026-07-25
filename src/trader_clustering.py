import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
import json
import os

def run_trader_clustering():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_dir = os.path.join(base_dir, 'data')

    print("1. Loading trade data for account feature extraction...")
    m = pd.read_csv(os.path.join(data_dir, 'merged_trades.csv'))
    acct_df = pd.read_csv(os.path.join(data_dir, 'account_summary.csv'))

    # Extract sentiment-dependent features per account
    fear_trades = m[m['classification'].isin(['Fear', 'Extreme Fear'])]
    greed_trades = m[m['classification'].isin(['Greed', 'Extreme Greed'])]

    fear_pnl = fear_trades.groupby('Account')['Closed PnL'].sum().reindex(acct_df['Account']).fillna(0)
    greed_pnl = greed_trades.groupby('Account')['Closed PnL'].sum().reindex(acct_df['Account']).fillna(0)

    fear_buy_ratio = fear_trades.groupby('Account')['Side'].apply(lambda x: (x == 'BUY').mean() if len(x)>0 else 0.5).reindex(acct_df['Account']).fillna(0.5)
    greed_buy_ratio = greed_trades.groupby('Account')['Side'].apply(lambda x: (x == 'BUY').mean() if len(x)>0 else 0.5).reindex(acct_df['Account']).fillna(0.5)

    acct_df['fear_pnl'] = fear_pnl.values
    acct_df['greed_pnl'] = greed_pnl.values
    acct_df['fear_buy_ratio'] = fear_buy_ratio.values
    acct_df['greed_buy_ratio'] = greed_buy_ratio.values
    acct_df['ls_shift'] = acct_df['greed_buy_ratio'] - acct_df['fear_buy_ratio']

    # Select clustering features
    features = ['total_pnl', 'win_rate', 'avg_trade_size', 'fear_pnl', 'greed_pnl', 'ls_shift']
    X = acct_df[features].fillna(0)

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # KMeans clustering into 4 clusters
    kmeans = KMeans(n_clusters=4, random_state=42, n_init=10)
    acct_df['cluster_id'] = kmeans.fit_predict(X_scaled)

    # Map cluster IDs to descriptive Archetype names based on cluster centroids
    cluster_means = acct_df.groupby('cluster_id')[features].mean()
    print("Cluster Means:\n", cluster_means)

    archetype_map = {}
    for cid in range(4):
        c_pnl = cluster_means.loc[cid, 'total_pnl']
        c_fear = cluster_means.loc[cid, 'fear_pnl']
        c_greed = cluster_means.loc[cid, 'greed_pnl']
        c_size = cluster_means.loc[cid, 'avg_trade_size']
        c_shift = cluster_means.loc[cid, 'ls_shift']

        if c_pnl > 1000000 and c_fear > c_greed:
            archetype_map[cid] = "Contrarian Whale"
        elif c_pnl > 300000 and c_greed > c_fear:
            archetype_map[cid] = "Momentum Scalper"
        elif c_size > 5000:
            archetype_map[cid] = "Institutional Systemic"
        else:
            archetype_map[cid] = "Sentiment-Vulnerable Retail"

    acct_df['archetype'] = acct_df['cluster_id'].map(archetype_map)

    # Perform 2D PCA for visual layout in dashboard
    pca = PCA(n_components=2)
    components = pca.fit_transform(X_scaled)
    acct_df['pca_x'] = components[:, 0]
    acct_df['pca_y'] = components[:, 1]

    # Save enriched account summary
    acct_df.to_csv(os.path.join(data_dir, 'account_clusters.csv'), index=False)

    print("\nAccount Archetype Distribution:")
    print(acct_df['archetype'].value_counts())

    # Export json for dashboard
    cluster_records = acct_df[['Account', 'rank', 'total_trades', 'total_pnl', 'win_rate', 'avg_trade_size', 'top_coin', 'archetype', 'pca_x', 'pca_y', 'fear_pnl', 'greed_pnl']].to_dict(orient='records')
    with open(os.path.join(data_dir, 'account_clusters.json'), 'w') as f:
        json.dump(cluster_records, f, indent=2)

    print("Trader Clustering Completed Successfully!")
    return acct_df

if __name__ == '__main__':
    run_trader_clustering()
