import pandas as pd
import numpy as np

# -----------------------------------------------------------
# 1. Min–Max Normalisation Function
# -----------------------------------------------------------
def min_max_norm(series):
    """
    Normalises a numeric pandas Series to a 0–1 scale using:
    
      X_norm = (X - X_min) / (X_max - X_min)
      
    Handles constant columns by returning 0.5 for all rows.
    """
    s = pd.to_numeric(series, errors='coerce')
    min_v, max_v = s.min(), s.max()
    if max_v - min_v == 0:
        return pd.Series([0.5] * len(s))   # avoid division by zero
    return (s - min_v) / (max_v - min_v)


# -----------------------------------------------------------
# 2. Dominance Score Calculation Function
# -----------------------------------------------------------
def compute_dominance(df):
    """
    Computes Dominance Score from 4 normalised variables:
      - User Rating (R_norm)
      - Sentiment (S_norm)
      - Monthly Active Users (U_norm)
      - IP Strength (I_norm)

    Using equal weights:
        R_w = 0.25
        S_w = 0.25
        U_w = 0.25
        I_w = 0.25

    Dominance = 0.25*R_norm + 0.25*S_norm + 0.25*U_norm + 0.25*I_norm
    """
    
    # Normalise the four components
    df["R_norm"] = min_max_norm(df["User_Rating_1to10"])
    df["S_norm"] = min_max_norm(df["avg_sentiment"])
    df["U_norm"] = min_max_norm(df["Monthly_Active_Users_Millions"])
    df["I_norm"] = min_max_norm(df["IP_Strength_0to1"])

    # Equal weights
    w_R = w_S = w_U = w_I = 0.25

    # Final Dominance Score
    df["Dominance"] = (
        w_R * df["R_norm"] +
        w_S * df["S_norm"] +
        w_U * df["U_norm"] +
        w_I * df["I_norm"]
    )

    return df


# -----------------------------------------------------------
# 3. Example Usage
# -----------------------------------------------------------
if __name__ == "__main__":
    file = r"C:\Disertation\processed\monthly_sentiment_50games.csv"  # example input
    df = pd.read_csv(file)

    df_with_dom = compute_dominance(df)
    df_with_dom.to_csv(r"C:\Disertation\processed\Dominance_Output.csv", index=False)

    print("Dominance Score calculation complete!")
