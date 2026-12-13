import pandas as pd, os, numpy as np
IN = r"C:\Disertation\processed\FINAL_with_Dominance_MONTHLY.csv"
OUT = r"C:\Disertation\processed\Company_Analysis"
os.makedirs(OUT, exist_ok=True)
df = pd.read_csv(IN, low_memory=False)
df['game_norm'] = df['game_norm'].astype(str).str.lower().str.strip()

agg = df.groupby('game_norm').agg(
    mean_sent=('avg_sentiment','mean'),
    sd_sent=('avg_sentiment','std'),
    n_months=('avg_sentiment','count')
).reset_index()
agg['cv_sent'] = agg['sd_sent'] / agg['mean_sent']
# Show games with mean_sent >= 7.5 and cv <= 0.10 (example threshold)
candidates = agg[(agg['mean_sent'] >= 7.5) & (agg['cv_sent'] <= 0.10)].sort_values(['mean_sent','cv_sent'], ascending=[False,True])
print("\nGames with high mean sentiment (>=7.5) and low CV (<=0.10):")
print(candidates.head(20).to_string(index=False))

agg.to_csv(os.path.join(OUT,"games_sentiment_cv.csv"), index=False)
print("\nSaved to:", OUT)
