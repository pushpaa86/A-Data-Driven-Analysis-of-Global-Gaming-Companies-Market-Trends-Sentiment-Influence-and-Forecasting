import pandas as pd, numpy as np, os, scipy.stats as stats
IN = r"C:\Disertation\processed\FINAL_with_Dominance_MONTHLY.csv"
OUT = r"C:\Disertation\processed\Company_Analysis"
os.makedirs(OUT, exist_ok=True)

df = pd.read_csv(IN, low_memory=False)
df['game_norm'] = df['game_norm'].astype(str).str.lower().str.strip()

rows = []
for g, grp in df.groupby('game_norm'):
    a = pd.to_numeric(grp['avg_sentiment'], errors='coerce')
    b = pd.to_numeric(grp['Monthly_Active_Users_Millions'], errors='coerce')
    # require at least 4 non-NA pairs
    valid = (~a.isna()) & (~b.isna())
    if valid.sum() < 4 or a.std(ddof=0)==0 or b.std(ddof=0)==0:
        corr = float('nan')
        pval = float('nan')
    else:
        corr, pval = stats.pearsonr(a[valid], b[valid])
    rows.append({'game_norm': g, 'corr_sent_users': corr, 'pval': pval, 'n': valid.sum()})
corr_df = pd.DataFrame(rows).sort_values('corr_sent_users', ascending=False)
print("\nTop 10 games with strongest positive correlation (sentiment vs users):")
print(corr_df.head(10).to_string(index=False))

corr_df.to_csv(os.path.join(OUT,"per_game_sentiment_users_corr.csv"), index=False)
print("\nSaved to:", OUT)
