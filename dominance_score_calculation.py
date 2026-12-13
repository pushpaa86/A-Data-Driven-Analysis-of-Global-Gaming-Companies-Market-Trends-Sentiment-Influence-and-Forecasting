# dominance_score_calculation.py
import pandas as pd
import numpy as np

# ----------- INPUT FILES -----------
sentiment_file = r"C:\Disertation\processed\monthly_sentiment_50games.csv"
meta_file = r"C:\Disertation\final\pushpa60_SORTED.csv"
output_file = r"C:\Disertation\processed\FINAL_with_Dominance_MONTHLY.csv"

# ----------- LOAD DATA -----------
sent = pd.read_csv(sentiment_file)
meta = pd.read_csv(meta_file)

# Clean meta file
meta = meta.rename(columns={'ï»¿Date': 'Date'})
meta['game_norm'] = meta['Game_Name'].str.lower().str.strip()

# Clean sentiment file
sent['game_norm'] = sent['game'].str.lower().str.strip()

# Merge metadata: ratings, users, ip strength
cols_needed = [
    'game_norm','User_Rating_1to10','Monthly_Active_Users_Millions',
    'IP_Strength_0to1','review_count'
]
meta_small = meta[['game_norm','User_Rating_1to10',
                   'Monthly_Active_Users_Millions','IP_Strength_0to1']].drop_duplicates()

df = sent.merge(meta_small, on='game_norm', how='left')

# ------ STEP 1: NORMALISATION FUNCTION ------
def minmax(series):
    mn, mx = series.min(), series.max()
    return (series - mn) / (mx - mn)

# Apply min–max normalisation
df['R_norm'] = minmax(df['User_Rating_1to10'])
df['S_norm'] = minmax(df['avg_sentiment'])
df['U_norm'] = minmax(df['Monthly_Active_Users_Millions'])
df['I_norm'] = minmax(df['IP_Strength_0to1'])

# ------ STEP 2: WEIGHTS ------
w_R = 0.25   # Rating
w_S = 0.25   # Sentiment
w_U = 0.25   # User engagement
w_I = 0.25   # IP strength

# ------ STEP 3: DOMINANCE SCORE ------
df['Dominance'] = (
    w_R * df['R_norm'] +
    w_S * df['S_norm'] +
    w_U * df['U_norm'] +
    w_I * df['I_norm']
)

# ------ SAVE OUTPUT ------
df.to_csv(output_file, index=False)
print("Saved:", output_file)
